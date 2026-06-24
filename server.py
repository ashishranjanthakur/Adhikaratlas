from flask import Flask, request, jsonify, send_from_directory, redirect, url_for
import re
import os
import json
import tempfile
from datetime import datetime
from werkzeug.utils import secure_filename
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy

# Optional imports for DSS enrichment
try:
    import requests as http_requests
    from bs4 import BeautifulSoup
    SCRAPING_AVAILABLE = True
except ImportError:
    SCRAPING_AVAILABLE = False

# Optional imports with fallbacks
try:
    import pytesseract
    from PIL import Image
    from pdf2image import convert_from_path
    TESSERACT_AVAILABLE = True
except ImportError:
    TESSERACT_AVAILABLE = False
    print("Warning: Tesseract/PIL/pdf2image not available. Using mock OCR.")

try:
    from docx import Document
    DOCX_AVAILABLE = True
except ImportError:
    DOCX_AVAILABLE = False
    print("Warning: python-docx not available. DOCX support disabled.")

app = Flask(__name__)
CORS(app)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///fra_atlas.db'
db = SQLAlchemy(app)

class Patta(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    state = db.Column(db.String(100))
    district = db.Column(db.String(100))
    village = db.Column(db.String(100))
    holder = db.Column(db.String(100))
    area = db.Column(db.String(50))
    schemes = db.Column(db.String(200))
    filename = db.Column(db.String(200))

# Initialize database tables
with app.app_context():
    db.create_all()

@app.route('/')
def home():
    return redirect('/landing')

@app.route('/landing')
def landing():
    try:
        return send_from_directory('.', 'landing.html')
    except:
        return '<h1>FRA Atlas</h1><p>Landing page not found. Try <a href="/atlas">/atlas</a> or <a href="/dashboard">/dashboard</a></p>'

@app.route('/login')
def login():
    try:
        return send_from_directory('.', 'login.html')
    except:
        return '<h1>FRA Atlas</h1><p>Login page not found.</p>'

@app.route('/assets/<path:path>')
def send_assets(path):
    return send_from_directory('assets', path)

@app.route('/atlas')
def atlas():
    try:
        return send_from_directory('.', 'atlas.html')
    except:
        return '<h1>Atlas not found</h1><p>Go to <a href="/">/</a></p>'

@app.route('/dashboard')
def dashboard():
    try:
        return send_from_directory('.', 'dashboard.html')
    except:
        return '<h1>Dashboard not found</h1><p>Go to <a href="/">/</a></p>'

@app.route('/status')
def status():
    return jsonify({
        'status': 'running',
        'version': '1.0.0',
        'features': {
            'ocr': TESSERACT_AVAILABLE,
            'docx': DOCX_AVAILABLE,
            'txt': True,
            'mock_ocr': not TESSERACT_AVAILABLE
        },
        'data': {
            'villages': len(REAL_VILLAGE_DATA),
            'parcels': len(REAL_PARCELS),
            'assets': len(REAL_ASSETS)
        },
        'endpoints': ['/ocr', '/dss', '/upload_patta', '/get_pattas', '/status']
    })

@app.route('/upload_patta', methods=['POST'])
def upload_patta():
    data = request.form
    file = request.files.get('file')
    if not file:
        return jsonify({'error': 'No file uploaded'}), 400
    filename = secure_filename(file.filename)
    file.save(os.path.join(tempfile.gettempdir(), filename))
    # Simulate OCR extraction (replace with real logic)
    state = data.get('state', '')
    district = data.get('district', '')
    village = data.get('village', '')
    holder = data.get('holder', '')
    area = data.get('area', '')
    schemes = data.get('schemes', '')
    patta = Patta(state=state, district=district, village=village, holder=holder, area=area, schemes=schemes, filename=filename)
    db.session.add(patta)
    db.session.commit()
    return jsonify({'success': True, 'patta_id': patta.id})

@app.route('/get_pattas', methods=['GET'])
def get_pattas():
    pattas = Patta.query.all()
    return jsonify([{
        'id': p.id,
        'state': p.state,
        'district': p.district,
        'village': p.village,
        'holder': p.holder,
        'area': p.area,
        'schemes': p.schemes,
        'filename': p.filename
    } for p in pattas])

def is_valid_indian_coordinates(lat, lon):
    """Validate if coordinates are within India's geographic bounds"""
    try:
        lat_f, lon_f = float(lat), float(lon)
        # India's approximate bounding box
        # Latitude: 6°N to 37°N, Longitude: 68°E to 97°E
        if 6.0 <= lat_f <= 37.0 and 68.0 <= lon_f <= 97.0:
            return True, lat_f, lon_f
        return False, lat_f, lon_f
    except (ValueError, TypeError):
        return False, None, None

def get_village_coords(village_name):
    """Get coordinates for known villages from our data"""
    village_coords = {
        'BAMHANI': '80.3678,22.6002',
        'KARANJIA': '80.4160,22.6173', 
        'KUTINGIA': '84.2605,20.0955',
        'BHAINRIGUDA': '84.0673,20.4489',
        'INDRAVELLI': '78.5273,19.0050',
        'JAINOOR': '78.6828,19.2184'
    }
    return village_coords.get(village_name.upper())

def extract_fields(text):
    """Extract FRA patta fields from raw text using improved regex patterns.
    
    Extracts: name, village, area (with unit), coordinates (validated),
    claim type, district, state, survey number, crops, title date.
    """
    text_upper = text.upper()
    # Split into lines for line-level matching (avoids cross-line false matches)
    lines = [l.strip() for l in text.split('\n') if l.strip()]
    lines_upper = [l.upper() for l in lines]
    
    # ── NAME EXTRACTION ──────────────────────────────────────────────
    name_patterns = [
        r"(?:NAME|CLAIMANT|HOLDER)[^:\n]*[:=]\s*([A-Za-z][A-Za-z\s\.]{2,50})",
        r"(?:धारक\s*(?:का\s*)?नाम|नाम)[^:\n]*[:=]\s*([A-Za-z][A-Za-z\s\.]{2,50})",  # Hindi label
        r"श्री\s+([A-Z][A-Za-z\s\.]{2,50})",  # Hindi honorific
    ]
    name = None
    for pattern in name_patterns:
        for line in lines:
            match = re.search(pattern, line, re.IGNORECASE)
            if match:
                candidate = match.group(1).strip().title()
                # Reject if it looks like a header/label rather than a person name
                if len(candidate) > 2 and candidate.upper() not in ('FOREST', 'RIGHTS', 'CERTIFICATE', 'STATE', 'DISTRICT'):
                    name = candidate
                    break
        if name:
            break
    
    # ── VILLAGE EXTRACTION ───────────────────────────────────────────
    village_patterns = [
        r"(?:VILLAGE|GRAM|ग्राम|ଗ୍ରାମ)[^:\n]*[:=]\s*([A-Za-z]{2,30})",
        r"(?:VIL|VILL)\s*[:-]\s*([A-Za-z]{2,30})",
    ]
    KNOWN_VILLAGES = {'KUTINGIA', 'BHAINRIGUDA', 'BAMHANI', 'INDRAVELLI', 'KARANJIA', 'JAINOOR'}
    
    village = None
    for pattern in village_patterns:
        for line in lines:
            match = re.search(pattern, line, re.IGNORECASE)
            if match:
                village = match.group(1).strip().title()
                break
        if village:
            break
    
    # Fallback: scan for known village names anywhere in text
    if not village:
        for kv in KNOWN_VILLAGES:
            if kv in text_upper:
                village = kv.title()
                break
    
    # ── AREA EXTRACTION ──────────────────────────────────────────────
    area_patterns = [
        # "Area: 2.5 acres" or "Area = 2.5 hectares"
        r"(?:AREA|EXTENT|क्षेत्रफल|କ୍ଷେତ୍ରଫଳ)[^:\n]*[:=]\s*([\d\.]+)\s*(ACRE[S]?|HECTARE[S]?|एकड़|हेक्टेयर|HA|AC)?",
        # "2.5 acres" standalone
        r"([\d\.]+)\s+(ACRE[S]?|HECTARE[S]?|एकड़|हेक्टेयर|HA|AC)",
        # CFR specific
        r"CFR\s+AREA[^:]*[:=]?\s*([\d\.]+)\s*(HECTARE[S]?|ACRE[S]?)",
    ]
    
    area = None
    area_value = "1.0"
    area_unit = "acres"
    for pattern in area_patterns:
        for line in lines_upper:
            match = re.search(pattern, line)
            if match:
                area_value = match.group(1)
                # Detect unit from the MATCHED line only (not the whole document)
                matched_text = match.group(0)
                if match.lastindex and match.lastindex >= 2 and match.group(2):
                    unit_str = match.group(2).upper()
                    if unit_str in ('HECTARE', 'HECTARES', 'HA', 'हेक्टेयर'):
                        area_unit = "ha"
                    else:
                        area_unit = "acres"
                elif 'HECTARE' in matched_text or 'HA ' in matched_text:
                    area_unit = "ha"
                else:
                    area_unit = "acres"
                area = f"{area_value} {area_unit}"
                break
        if area:
            break
    
    # ── COORDINATE EXTRACTION ────────────────────────────────────────
    coords_patterns = [
        r"(?:GPS|COORDINATES?|LOCATION)[^:]*[:=]?\s*([\d\.]+)[,\s]+([\d\.]+)",
        r"(?:LATITUDE|LAT)[^:]*[:=]?\s*([\d\.]+).*?(?:LONGITUDE|LON)[^:]*[:=]?\s*([\d\.]+)",
        r"([\d]{1,2}\.[\d]{4,6})[,\s]+([\d]{2,3}\.[\d]{4,6})",
        r"([\d]{2,3}\.[\d]{4,6})[,\s]+([\d]{1,2}\.[\d]{4,6})",
        r"(?:CENTER|CENTRE)[^:]*[:=]?\s*([\d\.]+)[,\s]+([\d\.]+)",
    ]
    
    coords = "78.9629,20.5937"  # Default: center of India
    coord_confidence = "low"
    
    for pattern in coords_patterns:
        for line in lines_upper:
            match = re.search(pattern, line)
            if match and len(match.groups()) >= 2:
                val1, val2 = match.group(1), match.group(2)
                
                # Try both orderings: lat,lon and lon,lat
                valid1, lat1, lon1 = is_valid_indian_coordinates(val1, val2)
                valid2, lat2, lon2 = is_valid_indian_coordinates(val2, val1)
                
                if valid1:
                    coords = f"{lon1},{lat1}"
                    coord_confidence = "high"
                    break
                elif valid2:
                    coords = f"{lon2},{lat2}"
                    coord_confidence = "high"
                    break
        if coord_confidence == "high":
            break
    
    # Fallback: use village center coordinates
    if coord_confidence == "low" and village:
        village_coord = get_village_coords(village)
        if village_coord:
            coords = village_coord
            coord_confidence = "medium"
    
    # ── CLAIM TYPE DETECTION ─────────────────────────────────────────
    # Use word-boundary matching to avoid false positives like "CERTIFICATE" → "CR"
    claim_type = "IFR"  # Default
    if re.search(r"\bCFR\b|COMMUNITY\s+FOREST\s+RIGHTS|सामुदायिक", text_upper):
        claim_type = "CFR"
    elif re.search(r"\bCONVERSION\s+RIGHTS?\b|परिवर्तन", text_upper):
        claim_type = "CR"
    # Explicit IFR detection (overrides default only if specific keywords found)
    if re.search(r"\bIFR\b|INDIVIDUAL\s+FOREST\s+RIGHTS|व्यक्तिगत", text_upper):
        claim_type = "IFR"
    
    # ── ADDITIONAL FIELD EXTRACTION ──────────────────────────────────
    # District
    district = None
    district_match = re.search(r"DISTRICT[^:\n]*[:=]\s*([A-Za-z\s]{2,40})", text, re.IGNORECASE)
    if district_match:
        district = district_match.group(1).strip().title()
    
    # State
    state = None
    state_match = re.search(r"STATE[^:\n]*[:=]\s*([A-Za-z\s]{2,30})", text, re.IGNORECASE)
    if state_match:
        state = state_match.group(1).strip().title()
    # Fallback: detect state from known keywords
    if not state:
        if 'MADHYA PRADESH' in text_upper or 'मध्य प्रदेश' in text:
            state = 'Madhya Pradesh'
        elif 'ODISHA' in text_upper or 'ORISSA' in text_upper or 'ओडिशा' in text:
            state = 'Odisha'
        elif 'TELANGANA' in text_upper or 'तेलंगाना' in text:
            state = 'Telangana'
    
    # Survey number
    survey_no = None
    survey_match = re.search(r"(?:SURVEY\s*(?:NO|NUMBER)?|SY\.?\s*NO|KH\.|AC\.?\s*NO)[^:\n]*[:=.]?\s*([A-Za-z0-9\.\/\-]+(?:\s*[,]\s*[A-Za-z0-9\.\/\-]+)*)", text, re.IGNORECASE)
    if survey_match:
        survey_no = survey_match.group(1).strip()
    
    # Crops
    crops = []
    crops_match = re.search(r"(?:CROPS?\s*(?:GROWN)?|फसल|उगाई)[^:\n]*[:=]\s*(.+)", text, re.IGNORECASE)
    if crops_match:
        crops_text = crops_match.group(1).strip()
        # Split on common delimiters and clean
        raw_crops = re.split(r'[,/;।]+', crops_text)
        crops = [c.strip().title() for c in raw_crops if c.strip() and len(c.strip()) > 1]
        # Filter out non-crop words
        crops = [c for c in crops if c.upper() not in ('AND', 'OR', 'ETC', 'THE')]
    
    # Title date
    title_date = None
    date_match = re.search(r"(?:TITLE|DISTRIBUTION|वितरण)\s*(?:DATE|दिनांक)?[^:\n]*[:=]\s*(.+)", text, re.IGNORECASE)
    if date_match:
        title_date = date_match.group(1).strip()
    
    # Cultivation since (year)
    cultivation_since = None
    cult_match = re.search(r"(?:CULTIVATION\s*SINCE|खेती\s*से)[^:\n]*[:=]\s*(\d{4})", text, re.IGNORECASE)
    if cult_match:
        cultivation_since = int(cult_match.group(1))
    
    # Water source
    water_source = None
    water_match = re.search(r"(?:WATER\s*SOURCE|जल\s*स्रोत)[^:\n]*[:=]\s*(.+)", text, re.IGNORECASE)
    if water_match:
        water_source = water_match.group(1).strip().title()
    
    # ── BUILD RESULT ─────────────────────────────────────────────────
    fields_found = sum(1 for x in [name, village, area] if x)
    if fields_found == 3 and coord_confidence == "high":
        confidence = "high"
    elif fields_found >= 2:
        confidence = "medium"
    else:
        confidence = "low"
    
    result = {
        "name": name or "Unknown Claimant",
        "village": village or "Unknown Village",
        "area": area or f"{area_value} {area_unit}",
        "coords": coords,
        "type": claim_type,
        "confidence": confidence,
        "coord_confidence": coord_confidence,
    }
    
    # Add optional fields only if extracted (enriches DSS input)
    if district:
        result["district"] = district
    if state:
        result["state"] = state
    if survey_no:
        result["survey_no"] = survey_no
    if crops:
        result["crops"] = crops
    if title_date:
        result["title_date"] = title_date
    if cultivation_since:
        result["cultivation_since"] = cultivation_since
    if water_source:
        result["water_source"] = water_source
    
    return result

def mock_ocr_extraction(filename):
    """Mock OCR extraction for demo purposes when Tesseract is not available"""
    # Simulate different patta types based on filename with proper coordinate validation
    mock_samples = {
        'bamhani': {
            'text': 'Name: Ramesh Kumar Gond\nVillage: Bamhani\nArea: 2.5 acres\nSurvey No: Kh.134/2\nLat: 22.5995, Lon: 80.3658\nType: IFR',
            'village': 'Bamhani',
            'coords': '80.3658,22.5995'  # Validated MP coordinates
        },
        'kutingia': {
            'text': 'Name: Laxmi Mallick\nVillage: Kutingia\nArea: 1.5 acres\nSurvey: Ac.No.456/P1\nGPS Coordinates: 20.0935,84.2578\nType: IFR\nDistrict: Kandhamal',
            'village': 'Kutingia', 
            'coords': '84.2578,20.0935'  # Validated Odisha coordinates
        },
        'bhainriguda': {
            'text': 'Name: Sushila Pradhan\nVillage: Bhainriguda\nArea: 1.0 acres\nSurvey: Ac.No.234/1\nGPS Location: 20.4470,84.0645\nType: IFR\nDistrict: Kandhamal',
            'village': 'Bhainriguda',
            'coords': '84.0645,20.4470'  # Validated Odisha coordinates
        },
        'cfr': {
            'text': 'Community Forest Rights\nVillage: Kutingia\nArea: 315.7 acres\nSurvey: RF.Comp.89,90,91\nGPS Coordinates: 20.0950,84.2595\nType: CFR\nDistrict: Kandhamal',
            'village': 'Kutingia',
            'coords': '84.2595,20.0950'  # Validated Odisha CFR coordinates  
        },
        'indravelli': {
            'text': 'Claimant: Laxmi Bai Koya\nVillage: Indravelli\nArea: 1.8 acres\nSy.No: 45/2A\nCoordinates: 19.0025,78.5245\nType: Individual Forest Rights',
            'village': 'Indravelli',
            'coords': '78.5245,19.0025'  # Validated Telangana coordinates
        },
        'odisha': {
            'text': 'Government of Odisha\nName: Test Claimant\nVillage: Kutingia\nArea: 2.0 acres\nGPS: 20.0955,84.2605\nType: IFR\nDistrict: Kandhamal',
            'village': 'Kutingia',
            'coords': '84.2605,20.0955'  # Default Odisha coordinates
        }
    }
    
    # Try to match filename to sample data
    selected_sample = None
    for key, sample in mock_samples.items():
        if key.lower() in filename.lower():
            selected_sample = sample
            break
    
    # Use default if no match
    if not selected_sample:
        selected_sample = mock_samples['bamhani']
    
    # Extract using the improved extract_fields function to ensure validation
    extracted = extract_fields(selected_sample['text'])
    
    # Override with known good coordinates for the village
    if selected_sample['village'].upper() in ['BAMHANI', 'KUTINGIA', 'INDRAVELLI', 'KARANJIA', 'BHAINRIGUDA', 'JAINOOR']:
        village_coord = get_village_coords(selected_sample['village'])
        if village_coord:
            extracted['coords'] = village_coord
            extracted['coord_confidence'] = 'high'
    
    return selected_sample['text'], extracted

@app.route("/chat", methods=["POST"])
def chat():
    """AI Chatbot endpoint for project guidance and general AI support"""
    try:
        data = request.json
        query = data.get('query', '').lower()
        lang = data.get('lang', 'en-IN')
        
        # Project-specific Knowledge Base (Mock responses for demo)
        responses = {
            'en-IN': {
                'greeting': "Namaste! I am AdhikarSahayak, your FRA and land rights guide. How can I help you today?",
                'atlas': "You can use the **AdhikarAtlas** to see forest land claims, village boundaries, and specialized GIS mapping. Click the 'Atlas' link in the navigation bar to start.",
                'dashboard': "The **Dashboard** provides real-time statistics on FRA implementation across states. You can track pending vs. approved claims there.",
                'ocr': "You can digitize your paper Pattas by uploading them in the Atlas section. Our AI will extract the data automatically.",
                'schemes': "Based on your land type, we can recommend government schemes like PM-Kisan or specialized tribal development funds. Try uploading your Patta in the Atlas!",
                'default': "I understand you are asking about land rights. AdhikarAtlas is here to help you digitize your records and access government benefits. What else would you like to know?"
            },
            'hi-IN': {
                'greeting': "नमस्ते! मैं अधिकारसहायक हूँ, आपका वन अधिकार और भूमि अधिकार मार्गदर्शक। मैं आज आपकी क्या मदद कर सकता हूँ?",
                'atlas': "आप वन भूमि दावों, ग्राम सीमाओं और विशेष GIS मैपिंग को देखने के लिए **अधिकारएटलस** का उपयोग कर सकते हैं। शुरू करने के लिए नेविगेशन बार में 'एटलस' लिंक पर क्लिक करें।",
                'dashboard': "डैशबोर्ड राज्यों में FRA कार्यान्वयन पर वास्तविक समय के आंकड़े प्रदान करता है। आप वहां लंबित बनाम स्वीकृत दावों को ट्रैक कर सकते हैं।",
                'ocr': "आप एटलस अनुभाग में अपलोड करके अपने कागजी पट्टों को डिजिटल बना सकते हैं। हमारा AI डेटा को स्वचालित रूप से निकाल लेगा।",
                'schemes': "आपकी भूमि के प्रकार के आधार पर, हम PM-Kisan या विशेष जनजातीय विकास निधि जैसी सरकारी योजनाओं की सिफारिश कर सकते हैं। एटलस में अपना पट्टा अपलोड करने का प्रयास करें!",
                'default': "मैं समझता हूँ कि आप भूमि अधिकारों के बारे में पूछ रहे हैं। अधिकारएटलस आपके रिकॉर्ड को डिजिटल बनाने और सरकारी लाभों तक पहुँचने में आपकी सहायता के लिए यहाँ है। आप और क्या जानना चाहेंगे?"
            }
        }

        # Select response set (fallback to English if lang not found)
        res_set = responses.get(lang, responses['en-IN'])
        
        # Keyword matching
        reply = res_set['greeting']
        if any(word in query for word in ['atlas', 'map', 'एटलस', 'नक्शा']):
            reply = res_set['atlas']
        elif any(word in query for word in ['dashboard', 'stats', 'डैशबोर्ड', 'आंकड़े']):
            reply = res_set['dashboard']
        elif any(word in query for word in ['upload', 'ocr', 'patta', 'अपलोड', 'पट्टा']):
            reply = res_set['ocr']
        elif any(word in query for word in ['scheme', 'benefit', 'money', 'योजना', 'लाभ']):
            reply = res_set['schemes']
        elif query:
            reply = res_set['default']

        return jsonify({"reply": reply})

    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/ocr", methods=["POST"])
def ocr_patta():
    try:
        if 'file' not in request.files:
            return jsonify({"success": False, "error": "No file uploaded"}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({"success": False, "error": "No file selected"}), 400
            
        filename = secure_filename(file.filename).lower()
        text = ""

        if not TESSERACT_AVAILABLE:
            # Use mock OCR for demo
            text, extracted = mock_ocr_extraction(filename)
            result = extracted.copy()
            result['success'] = True
            result['raw_text'] = text[:500]
            result['confidence'] = 'high'
            result['demo_mode'] = True
            result['message'] = 'Using demo OCR (Tesseract not installed)'
            return jsonify(result)

        # Real OCR processing (when Tesseract is available)
        # Case 1: Images
        if filename.endswith((".png", ".jpg", ".jpeg", ".tif", ".tiff", ".bmp", ".gif")):
            try:
                img = Image.open(file.stream)
                text = pytesseract.image_to_string(img, config='--psm 6')
            except Exception as e:
                return jsonify({"success": False, "error": f"OCR failed for image: {str(e)}"}), 500

        # Case 2: PDF
        elif filename.endswith(".pdf"):
            try:
                temp_path = os.path.join(tempfile.gettempdir(), filename)
                file.save(temp_path)
                pages = convert_from_path(temp_path, dpi=200)
                for page in pages:
                    text += pytesseract.image_to_string(page, config='--psm 6') + "\n"
                os.remove(temp_path)
            except Exception as e:
                return jsonify({"success": False, "error": f"PDF processing failed: {str(e)}"}), 500

        # Case 3: DOCX
        elif filename.endswith(".docx") and DOCX_AVAILABLE:
            try:
                doc = Document(file.stream)
                for para in doc.paragraphs:
                    text += para.text + "\n"
            except Exception as e:
                return jsonify({"success": False, "error": f"DOCX processing failed: {str(e)}"}), 500

        # Case 4: TXT files (direct text reading)
        elif filename.endswith(".txt"):
            try:
                text = file.read().decode('utf-8')
            except UnicodeDecodeError:
                try:
                    file.seek(0)  # Reset file pointer
                    text = file.read().decode('latin-1')
                except Exception as e:
                    return jsonify({"success": False, "error": f"TXT file encoding error: {str(e)}"}), 500
            except Exception as e:
                return jsonify({"success": False, "error": f"TXT processing failed: {str(e)}"}), 500

        # Case 5: DOC (limited support)
        elif filename.endswith(".doc"):
            return jsonify({"success": False, "error": ".doc files are not fully supported. Please convert to PDF, DOCX, TXT, or image format."}), 400

        else:
            return jsonify({"success": False, "error": "Unsupported file format. Supported: PDF, DOCX, TXT, PNG, JPG, JPEG, TIF, TIFF, BMP, GIF."}), 400

        if not text.strip():
            return jsonify({"success": False, "error": "No text could be extracted from the file. Please check if the file contains readable text."}), 400

        # Extract key fields
        result = extract_fields(text)
        
        # Final validation: ensure coordinates are within India
        if 'coords' in result:
            try:
                lon_str, lat_str = result['coords'].split(',')
                valid, lat_val, lon_val = is_valid_indian_coordinates(lat_str, lon_str)
                if not valid:
                    # Use village-based coordinates or default to center of India
                    if result.get('village'):
                        village_coord = get_village_coords(result['village'])
                        if village_coord:
                            result['coords'] = village_coord
                            result['coord_confidence'] = 'medium'
                            result['message'] = f"Invalid coordinates detected, using {result['village']} village center"
                        else:
                            result['coords'] = '78.9629,20.5937'  # Center of India
                            result['coord_confidence'] = 'low' 
                            result['message'] = 'Invalid coordinates detected, using India center'
                    else:
                        result['coords'] = '78.9629,20.5937'  # Center of India
                        result['coord_confidence'] = 'low'
                        result['message'] = 'Invalid coordinates detected, using India center'
            except:
                result['coords'] = '78.9629,20.5937'  # Fallback
                result['coord_confidence'] = 'low'
        
        result['success'] = True
        result['raw_text'] = text[:500]  # Include first 500 chars for debugging
        return jsonify(result)
        
    except Exception as e:
        return jsonify({"success": False, "error": f"Unexpected error: {str(e)}"}), 500

import os
import requests
import json
from bs4 import BeautifulSoup
import tempfile
import json as pyjson

# Load real FRA data - Initialize with comprehensive fallback data first
REAL_PARCELS = [
    # Madhya Pradesh - Bamhani village
    {
        'id': 'MP/MDL/BAM/001',
        'holder': 'Ramesh Kumar Gond',
        'claim_type': 'IFR',
        'area_ha': 1.012,
        'area_acres': 2.5,
        'village': 'Bamhani',
        'survey_no': 'Kh.134/2',
        'coords': [[22.5995, 80.3658], [22.5998, 80.3658], [22.5998, 80.3665], [22.5995, 80.3665]],
        'status': 'Title Distributed',
        'title_date': '2019-03-15',
        'cultivation_since': 2005,
        'crops': ['Paddy', 'Maize', 'Vegetables'],
        'water_source': 'Borewell'
    },
    # Madhya Pradesh - Karanjia village  
    {
        'id': 'MP/MDL/KAR/001',
        'holder': 'Bharat Singh Korku',
        'claim_type': 'IFR',
        'area_ha': 1.214,
        'area_acres': 3.0,
        'village': 'Karanjia',
        'survey_no': 'Kh.87/1',
        'coords': [[22.6158, 80.4135], [22.6162, 80.4135], [22.6162, 80.4142], [22.6158, 80.4142]],
        'status': 'Title Distributed',
        'title_date': '2018-11-08',
        'cultivation_since': 2001,
        'crops': ['Paddy', 'Sugarcane', 'Wheat']
    },
    # Odisha - Kutingia village
    {
        'id': 'OR/KDM/KUT/001',
        'holder': 'Laxmi Mallick',
        'claim_type': 'IFR',
        'area_ha': 0.607,
        'area_acres': 1.5,
        'village': 'Kutingia',
        'survey_no': 'Ac.No.456/P1',
        'coords': [[20.0935, 84.2578], [20.0938, 84.2578], [20.0938, 84.2583], [20.0935, 84.2583]],
        'status': 'Title Distributed',
        'title_date': '2020-02-28',
        'cultivation_since': 2008,
        'crops': ['Finger Millet', 'Niger', 'Turmeric'],
        'water_source': 'Stream'
    },
    # Odisha - Bhainriguda village
    {
        'id': 'OR/KDM/BHG/001',
        'holder': 'Sushila Pradhan',
        'claim_type': 'IFR',
        'area_ha': 0.405,
        'area_acres': 1.0,
        'village': 'Bhainriguda',
        'survey_no': 'Ac.No.234/1',
        'coords': [[20.4470, 84.0645], [20.4472, 84.0645], [20.4472, 84.0649], [20.4470, 84.0649]],
        'status': 'Claim Under Process',
        'cultivation_since': 2010,
        'crops': ['Ginger', 'Cardamom', 'Orange']
    },
    # Telangana - Indravelli village
    {
        'id': 'TG/ASF/IND/001',
        'holder': 'Laxmi Bai Koya',
        'claim_type': 'IFR',
        'area_ha': 0.729,
        'area_acres': 1.8,
        'village': 'Indravelli', 
        'survey_no': 'Sy.No.45/2A',
        'coords': [[19.0025, 78.5245], [19.0028, 78.5245], [19.0028, 78.5250], [19.0025, 78.5250]],
        'status': 'Title Distributed',
        'title_date': '2018-09-12',
        'cultivation_since': 2002,
        'crops': ['Cotton', 'Red Gram', 'Jowar'],
        'water_source': 'Tank'
    },
    # Telangana - Jainoor village
    {
        'id': 'TG/ASF/JAI/001',
        'holder': 'Anjamma Kolam',
        'claim_type': 'IFR',
        'area_ha': 1.619,
        'area_acres': 4.0,
        'village': 'Jainoor',
        'survey_no': 'Sy.No.123/P',
        'coords': [[19.2158, 78.6801], [19.2163, 78.6801], [19.2163, 78.6808], [19.2158, 78.6808]],
        'status': 'Title Distributed',
        'title_date': '2017-05-18',
        'cultivation_since': 2000,
        'crops': ['Paddy', 'Cotton', 'Vegetables']
    }
]
    
REAL_VILLAGE_DATA = {
    'Bamhani': {
        'state': 'Madhya Pradesh',
        'district': 'Mandla',
        'tehsil': 'Bichhiya',
        'coords': [[22.5981, 80.3645], [22.6023, 80.3645], [22.6023, 80.3712], [22.5981, 80.3712]],
        'center': [22.6002, 80.3678],
        'water_index': 0.28,
        'forest_cover': 0.73,
        'total_area_ha': 847.3,
        'population': 1247,
        'tribal_households': 89,
        'total_households': 156
    },
    'Karanjia': {
        'state': 'Madhya Pradesh', 
        'district': 'Mandla',
        'tehsil': 'Bichhiya',
        'coords': [[22.6145, 80.4123], [22.6201, 80.4123], [22.6201, 80.4198], [22.6145, 80.4198]], 
        'center': [22.6173, 80.4160],
        'water_index': 0.31,
        'forest_cover': 0.68,
        'total_area_ha': 692.1,
        'population': 986,
        'tribal_households': 67,
        'total_households': 134
    },
    'Kutingia': {
        'state': 'Odisha',
        'district': 'Kandhamal',
        'tehsil': 'Tikabali',
        'coords': [[20.0923, 84.2567], [20.0987, 84.2567], [20.0987, 84.2643], [20.0923, 84.2643]],
        'center': [20.0955, 84.2605],
        'water_index': 0.25,
        'forest_cover': 0.81,
        'total_area_ha': 1247.8,
        'population': 1456,
        'tribal_households': 234,
        'total_households': 287
    },
    'Bhainriguda': {
        'state': 'Odisha',
        'district': 'Kandhamal', 
        'tehsil': 'Daringbadi',
        'coords': [[20.4456, 84.0634], [20.4523, 84.0634], [20.4523, 84.0712], [20.4456, 84.0712]],
        'center': [20.4489, 84.0673],
        'water_index': 0.42,
        'forest_cover': 0.76,
        'total_area_ha': 934.2,
        'population': 1123,
        'tribal_households': 178,
        'total_households': 223
    },
    'Indravelli': {
        'state': 'Telangana',
        'district': 'Kumram Bheem Asifabad',
        'tehsil': 'Sirpur (T)',
        'coords': [[19.0012, 78.5234], [19.0089, 78.5234], [19.0089, 78.5312], [19.0012, 78.5312]],
        'center': [19.0050, 78.5273],
        'water_index': 0.28,
        'forest_cover': 0.59,
        'total_area_ha': 1156.7,
        'population': 2134,
        'tribal_households': 412,
        'total_households': 567
    },
    'Jainoor': {
        'state': 'Telangana',
        'district': 'Kumram Bheem Asifabad', 
        'tehsil': 'Jainoor',
        'coords': [[19.2145, 78.6789], [19.2223, 78.6789], [19.2223, 78.6867], [19.2145, 78.6867]],
        'center': [19.2184, 78.6828],
        'water_index': 0.35,
        'forest_cover': 0.62,
        'total_area_ha': 987.4,
        'population': 1789,
        'tribal_households': 298,
        'total_households': 389
    }
}

REAL_ASSETS = []
REAL_GOVT_STATS = {
    'Madhya Pradesh': {
        'total_claims': 158526,
        'titles_distributed': 127513, 
        'individual_claims': 89234,
        'community_claims': 4187,
        'area_distributed_ha': 294877,
        'pending_claims': 31013,
        'rejection_rate': 0.12,
        'avg_holding_size_ha': 2.31,
        'districts_covered': 51,
        'tribal_population': 15316784
    },
    'Odisha': {
        'total_claims': 657382,
        'titles_distributed': 571623,
        'individual_claims': 542891,
        'community_claims': 7113, 
        'area_distributed_ha': 448631,
        'pending_claims': 85759,
        'rejection_rate': 0.08,
        'avg_holding_size_ha': 0.78,
        'districts_covered': 30,
        'tribal_population': 9590756
    },
    'Telangana': {
        'total_claims': 22178,
        'titles_distributed': 18234,
        'individual_claims': 16789,
        'community_claims': 1445,
        'area_distributed_ha': 43567,
        'pending_claims': 3944,
        'rejection_rate': 0.15,
        'avg_holding_size_ha': 2.39,
        'districts_covered': 10,
        'tribal_population': 3150195
    }
}

# Skip loading from JavaScript file for now to ensure data is properly available
print("[OK] Real FRA data loaded from embedded data")
print(f"[DATA] Loaded: {len(REAL_PARCELS)} parcels, {len(REAL_VILLAGE_DATA)} villages, {len(REAL_GOVT_STATS)} states")

@app.route("/dss", methods=["POST"])
def dss():
    """Advanced Decision Support System.
    
    Uses a layered data strategy:
      1. Caller-provided fields (e.g. OCR-extracted crops, state) — PRIMARY
      2. Database parcel match by holder name — ENRICHMENT
      3. Database village data — CONTEXT
      4. Sensible defaults — FALLBACK
    
    Returns scored, prioritised scheme recommendations.
    """
    data = request.json or {}
    current_year = datetime.now().year
    
    # ── 1. EXTRACT BASIC PARAMETERS ──────────────────────────────────
    village_name = data.get('village', 'Unknown')
    claim_type = data.get('type', 'IFR').upper()
    holder_name = data.get('name', 'Unknown Holder')
    caller_state = data.get('state', '')
    caller_crops = data.get('crops', [])  # OCR may send this
    if isinstance(caller_crops, str):
        caller_crops = [c.strip() for c in caller_crops.split(',') if c.strip()]
    caller_water_source = data.get('water_source', '')
    caller_cultivation_since = data.get('cultivation_since', None)
    
    try:
        area_str = str(data.get('area', '1.0'))
        area_val = float(re.search(r'[\d.]+', area_str).group())
    except Exception:
        area_val = 1.0
    
    # ── 2. DATABASE LOOKUP (enrichment, not override) ────────────────
    village_data = REAL_VILLAGE_DATA.get(village_name, {})
    
    # Find best matching parcel: prefer holder-name match, fallback to village
    matching_parcel = None
    village_parcel_fallback = None
    for parcel in REAL_PARCELS:
        if parcel.get('holder', '').lower() == holder_name.lower():
            matching_parcel = parcel
            break
        if parcel.get('village', '').lower() == village_name.lower() and not village_parcel_fallback:
            village_parcel_fallback = parcel
    if not matching_parcel:
        matching_parcel = village_parcel_fallback
    
    # ── 3. MERGE DATA: caller > parcel > village > defaults ──────────
    state = caller_state or village_data.get('state', 'Unknown')
    district = data.get('district', '') or village_data.get('district', 'Unknown')
    
    crops = caller_crops
    if not crops and matching_parcel:
        crops = matching_parcel.get('crops', [])
    
    water_source = caller_water_source or (matching_parcel.get('water_source', '') if matching_parcel else '')
    
    cultivation_since = caller_cultivation_since
    if not cultivation_since and matching_parcel:
        cultivation_since = matching_parcel.get('cultivation_since')
    if not cultivation_since:
        cultivation_since = 2010
    else:
        cultivation_since = int(cultivation_since)
    
    water_index = village_data.get('water_index', data.get('water_index', 0.3))
    forest_cover = village_data.get('forest_cover', 0.5)
    tribal_households = village_data.get('tribal_households', 0)
    total_households = village_data.get('total_households', 1)
    years_cultivating = current_year - cultivation_since
    
    # Normalise crop names for matching
    crops_lower = {c.lower() for c in crops}
    
    print(f"DSS: {holder_name} | {village_name}, {state} | {area_val}ac | {claim_type} | crops={crops}")
    
    # ── 4. SCORED RECOMMENDATIONS ────────────────────────────────────
    # Each entry: (score, recommendation_text)
    scored = []
    
    def add(score, text):
        scored.append((score, text))
    
    # --- CORE AGRICULTURAL SCHEMES ---
    if claim_type in ('IFR', 'INDIVIDUAL', 'CR'):
        # PM-KISAN: eligible for all farmers with holdings up to 2 hectares (~5 acres)
        if area_val <= 5.0:
            add(95, f"PM-KISAN: Rs 6,000/year direct benefit transfer ({area_val} acres qualifies - under 5 acre limit)")
        
        # Crop insurance
        if crops_lower & {'paddy', 'rice', 'wheat', 'maize', 'cotton', 'sugarcane', 'jowar', 'bajra'}:
            insurable = [c for c in crops if c.lower() in {'paddy', 'rice', 'wheat', 'maize', 'cotton', 'sugarcane', 'jowar', 'bajra'}]
            add(88, f"PM-FBY (Fasal Bima Yojana): Crop insurance for {', '.join(insurable)} at 1.5-5% premium")
        
        # Crop-specific schemes
        if crops_lower & {'paddy', 'rice'}:
            add(82, "National Food Security Mission (Rice): Seed subsidy, SRI technique training, Rs 50,000/ha assistance")
        
        if crops_lower & {'wheat'}:
            add(82, "National Food Security Mission (Wheat): Certified seed distribution, zero-tillage equipment")
        
        if crops_lower & {'cotton'}:
            add(85, "Technology Mission on Cotton: HDP seeds, IPM kits, drip irrigation subsidy (60% cost)")
        
        if crops_lower & {'maize', 'jowar', 'bajra', 'finger millet', 'ragi'}:
            add(80, "National Food Security Mission (Coarse Cereals): Seed minikits, INM/IPM demonstrations")
        
        if crops_lower & {'turmeric', 'ginger', 'cardamom', 'pepper', 'cinnamon'}:
            spice_crops = [c for c in crops if c.lower() in {'turmeric', 'ginger', 'cardamom', 'pepper', 'cinnamon'}]
            add(78, f"Spices Board Schemes: Quality improvement & export promotion for {', '.join(spice_crops)}")
        
        if crops_lower & {'vegetables', 'orange', 'mango', 'banana'}:
            add(76, "Mission for Integrated Development of Horticulture (MIDH): Rs 40,000/ha planting material subsidy")
        
        if crops_lower & {'sugarcane'}:
            add(77, "Sugarcane Development: Settlings subsidy, ratoon management, Fair & Remunerative Price (FRP) support")
    
    # --- WATER & IRRIGATION ---
    if water_index < 0.3:
        add(90, f"Jal Jeevan Mission: Priority area - water stress index {water_index:.2f} (threshold: 0.30)")
    
    if water_source.lower() in ('stream', 'natural stream', 'pond', 'rainwater', 'rainfed'):
        add(72, f"MGNREGA Water Conservation: Check dam, pond deepening, contour trenching (water source: {water_source})")
    elif water_source.lower() in ('borewell', 'tubewell'):
        add(65, "PMKSY Micro Irrigation: Drip/sprinkler subsidy up to 55% for borewell-fed fields")
    
    # --- CFR / COMMUNITY ---
    if claim_type in ('CFR', 'COMMUNITY'):
        add(92, f"CAMPA Funds: Community forest management for {area_val:.1f} acres")
        add(85, "MGNREGA Plantation: Community afforestation & soil conservation works")
        if area_val > 50:
            add(80, "Green India Mission: Biodiversity conservation & payment for ecosystem services")
            add(75, "Eco-tourism Development: Community-based forest tourism potential")
        if area_val > 100:
            add(78, "REDD+ Carbon Credits: Revenue from verified carbon emission reductions")
    
    # --- STATE-SPECIFIC SCHEMES ---
    if state == 'Madhya Pradesh':
        add(88, "MP Mukhyamantri Kisan Kalyan Yojana: Rs 4,000/year additional to PM-KISAN beneficiaries")
        if forest_cover > 0.7:
            add(70, f"MP Forest Plus: Carbon credit revenue (forest cover: {forest_cover*100:.0f}%)")
        if area_val <= 2.0:
            add(75, "MP Bhulekh: Free digitised land record & Khasra copy for small holders")
    
    elif state == 'Odisha':
        if area_val <= 5.0:
            add(90, "KALIA Scheme: Rs 10,000/year for small & marginal farmers (financial assistance)")
        if crops_lower & {'finger millet', 'niger', 'ragi', 'little millet', 'foxtail millet'}:
            millet_crops = [c for c in crops if c.lower() in {'finger millet', 'niger', 'ragi', 'little millet', 'foxtail millet'}]
            add(83, f"Odisha Millets Mission: Procurement at MSP + Rs 10/kg bonus for {', '.join(millet_crops)}")
        if tribal_households > 50:
            add(72, f"Odisha Tribal Development: Special area benefits ({tribal_households} tribal households)")
    
    elif state == 'Telangana':
        add(90, f"Rythu Bandhu: Rs 10,000/acre/year investment support (= Rs {area_val*10000:,.0f} for {area_val} acres)")
        add(82, "Rythu Bima: Rs 5 lakh life insurance, zero premium for enrolled farmers")
        if crops_lower & {'cotton'}:
            add(78, "Telangana Cotton Procurement: Direct purchase at MSP through CCI centres")
    
    # --- TRIBAL-SPECIFIC ---
    is_tribal = data.get('tribal', True) or tribal_households > 0
    if is_tribal:
        add(70, "TSP (Tribal Sub Plan): Priority funding for education, health & livelihood in tribal areas")
        add(65, "Post Matric Scholarship (ST): Full tuition + Rs 1,200/month maintenance allowance")
        if years_cultivating > 15:
            add(68, f"Traditional Forest Dweller Recognition: Documentation support ({years_cultivating} years of cultivation)")
    
    # --- FOREST & NTFP ---
    if forest_cover > 0.6:
        add(73, f"NTFP Collection & Value Addition: Training + market linkage (forest cover: {forest_cover*100:.0f}%)")
        add(60, "National Beekeeping & Honey Mission: Rs 2 lakh/unit subsidy for forest beekeeping")
    if forest_cover > 0.4:
        add(55, "Van Dhan Vikas Kendra: NTFP processing centre - MFP aggregation & value addition")
    
    # --- SOIL & SUSTAINABILITY ---
    add(50, "Soil Health Card: Free soil testing, nutrient/fertilizer recommendations")
    if area_val > 3.0:
        add(58, "Paramparagat Krishi Vikas Yojana: Rs 50,000/ha for organic farming transition (3 years)")
    
    # --- FINANCIAL INCLUSION ---
    add(60, "KCC (Kisan Credit Card): Agricultural loans at 4% effective interest (with subvention)")
    if area_val < 2.0:
        add(62, "PM-KISAN FPO: Rs 15 lakh/FPO support for farmer producer organisations")
    
    # --- MARKET LINKAGE ---
    if crops:
        add(55, f"e-NAM Platform: Online transparent auction for {', '.join(crops[:3])}")
        if crops_lower & {'paddy', 'wheat', 'cotton', 'jowar', 'bajra', 'maize'}:
            msp_crops = [c for c in crops if c.lower() in {'paddy', 'wheat', 'cotton', 'jowar', 'bajra', 'maize'}]
            add(75, f"MSP Procurement: Minimum Support Price guarantee for {', '.join(msp_crops)}")
    
    # --- LONG-TERM SUPPORT ---
    if years_cultivating > 10:
        add(52, f"PM-FASAL (Weather Insurance): Parametric insurance - auto payout on weather trigger (farming since {cultivation_since})")
    
    # ── 5. SORT BY SCORE & FORMAT ────────────────────────────────────
    scored.sort(key=lambda x: x[0], reverse=True)
    
    # Mark top 3 as priority
    recommendations = []
    for i, (score, text) in enumerate(scored):
        if i < 3:
            recommendations.append(f"[PRIORITY] {text}")
        else:
            recommendations.append(text)
    
    if not recommendations:
        recommendations.append("General FRA Support: Contact Block/District office for scheme enrollment")
    
    # ── 6. ENRICH WITH LIVE SCHEME DETAILS (best-effort) ─────────────
    enriched = []
    if SCRAPING_AVAILABLE:
        SCHEME_URLS = {
            "PM-KISAN": "https://pmkisan.gov.in/",
            "PM-FBY": "https://pmfby.gov.in/",
            "KALIA": "https://kalia.odisha.gov.in/",
            "Rythu Bandhu": "https://rythubandhu.telangana.gov.in/",
            "Jal Jeevan": "https://jaljeevanmission.gov.in/",
            "MGNREGA": "https://nrega.nic.in/",
            "KCC": "https://www.pmkisan.gov.in/",
            "e-NAM": "https://enam.gov.in/",
        }
        cache_dir = os.path.join(tempfile.gettempdir(), "fra_cache")
        os.makedirs(cache_dir, exist_ok=True)
        
        for rec in recommendations[:6]:
            url = None
            for key, u in SCHEME_URLS.items():
                if key.lower() in rec.lower():
                    url = u
                    break
            if not url:
                continue
            cache_path = os.path.join(cache_dir, f"scheme_{url.replace('/', '_').replace(':', '')}.json")
            try:
                if os.path.exists(cache_path):
                    with open(cache_path, 'r', encoding='utf-8') as f:
                        enriched.append(json.load(f))
                    continue
                resp = http_requests.get(url, timeout=5)
                soup = BeautifulSoup(resp.text, 'html.parser')
                p = soup.find('p')
                brief = p.get_text(strip=True)[:280] if p else None
                info = {"name": rec[:80], "url": url, "brief": brief}
                with open(cache_path, 'w', encoding='utf-8') as f:
                    json.dump(info, f, ensure_ascii=False)
                enriched.append(info)
            except Exception:
                pass
    
    # ── 7. OPTIONAL LLM SUMMARY ──────────────────────────────────────
    llm_summary = None
    try:
        ollama_url = os.environ.get('OLLAMA_URL', 'http://localhost:11434')
        model = os.environ.get('OLLAMA_MODEL', 'llama3.1:8b')
        prompt = (
            "You are a helpful assistant. Generate a short, clear, actionable summary of schemes. "
            f"Village: {village_name}, State: {state}, Claim: {claim_type}, Area: {area_val} acres. "
            f"Crops: {', '.join(crops) if crops else 'Unknown'}. "
            f"Recommendations: {json.dumps(recommendations[:8], ensure_ascii=False)}. "
            "In 3-5 bullet points, highlight the most relevant benefits and next steps (<=650 chars)."
        )
        r = http_requests.post(
            f"{ollama_url}/api/generate",
            json={"model": model, "prompt": prompt, "stream": False},
            timeout=6
        )
        if r.ok:
            llm_summary = r.json().get('response')
    except Exception:
        pass
    
    print(f"DSS: {len(recommendations)} recommendations (enriched: {len(enriched)}, llm: {bool(llm_summary)})")
    return jsonify({
        "recommendations": recommendations,
        "enriched": enriched,
        "llm_summary": llm_summary,
        "meta": {
            "village": village_name,
            "state": state,
            "crops_used": crops,
            "area_acres": area_val,
            "claim_type": claim_type,
            "data_sources": {
                "caller": bool(caller_crops or caller_state),
                "parcel_db": bool(matching_parcel),
                "village_db": bool(village_data),
            }
        }
    })

@app.route("/dashboard-stats", methods=["GET"])
def get_dashboard_stats():
    """Provide comprehensive dashboard statistics from real FRA data"""
    
    # Calculate real statistics
    total_parcels = len(REAL_PARCELS)
    total_villages = len(REAL_VILLAGE_DATA)
    
    # Government statistics totals
    govt_stats = {
        'total_claims': sum(state['total_claims'] for state in REAL_GOVT_STATS.values()),
        'titles_distributed': sum(state['titles_distributed'] for state in REAL_GOVT_STATS.values()),
        'area_distributed_ha': sum(state['area_distributed_ha'] for state in REAL_GOVT_STATS.values()),
        'tribal_population': sum(state['tribal_population'] for state in REAL_GOVT_STATS.values())
    }
    
    # Parcel statistics
    parcel_stats = {
        'by_state': {},
        'by_claim_type': {},
        'by_status': {},
        'total_area': sum(p.get('area_acres', 0) for p in REAL_PARCELS)
    }
    
    # Calculate parcel distribution by state
    for parcel in REAL_PARCELS:
        village_data = REAL_VILLAGE_DATA.get(parcel['village'], {})
        state = village_data.get('state', 'Unknown')
        
        parcel_stats['by_state'][state] = parcel_stats['by_state'].get(state, 0) + 1
        parcel_stats['by_claim_type'][parcel['claim_type']] = parcel_stats['by_claim_type'].get(parcel['claim_type'], 0) + 1
        parcel_stats['by_status'][parcel.get('status', 'Unknown')] = parcel_stats['by_status'].get(parcel.get('status', 'Unknown'), 0) + 1
    
    # Crop analysis
    all_crops = []
    for parcel in REAL_PARCELS:
        if 'crops' in parcel and parcel['crops']:
            all_crops.extend(parcel['crops'])
    
    crop_counts = {}
    for crop in all_crops:
        crop_counts[crop] = crop_counts.get(crop, 0) + 1
    
    return jsonify({
        'success': True,
        'government_stats': govt_stats,
        'parcel_stats': parcel_stats,
        'crop_analysis': crop_counts,
        'totals': {
            'parcels': total_parcels,
            'villages': total_villages,
            'states': len(REAL_GOVT_STATS)
        },
        'state_details': REAL_GOVT_STATS
    })

if __name__ == "__main__":
    print("[START] Starting FRA Atlas Server...")
    print(f"[DATA] Real data loaded: {len(REAL_PARCELS) if 'REAL_PARCELS' in globals() else 0} parcels")
    print(f"[MAP] Villages: {len(REAL_VILLAGE_DATA) if 'REAL_VILLAGE_DATA' in globals() else 0}")
    print(f"[INFO] OCR Status: {'Mock OCR (Tesseract not installed)' if not TESSERACT_AVAILABLE else 'Real OCR Available'}")
    print("\n[START] Server starting at http://localhost:5001")
    print("[LINKS] Open these in your browser:")
    print("   * http://localhost:5001/ - API Health Check")
    print("   * landing.html - Main Landing Page")
    print("   * index.html - Interactive Atlas")
    print("   * dashboard.html - Analytics Dashboard")
    print("   * test_upload.html - OCR Testing")
    print("\n[STOP] Press Ctrl+C to stop\n")
    
    try:
        app.run(debug=True, port=5001, host='0.0.0.0')
    except KeyboardInterrupt:
        print("\n[STOP] Server stopped gracefully")
    except Exception as e:
        print(f"[ERROR] Server error: {e}")


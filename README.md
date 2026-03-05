# AdhikarAtlas - FRA (Forest Rights Act) Prototype

**AI-powered FRA Atlas & Decision Support System for transparent, data-driven forest rights monitoring and tribal empowerment.**

## 🎯 Overview

AdhikarAtlas is a comprehensive digital platform that combines:
- **OCR-based data digitization** for FRA patta documents
- **Interactive WebGIS mapping** with village boundaries and claim parcels
- **AI asset mapping** with satellite imagery simulation
- **Decision Support System (DSS)** for government scheme recommendations
- **Real-time dashboard** with analytics and government statistics

Built for hackathons and demonstrations of digital governance solutions in tribal areas of India.

## 🏛️ Real Data Sources

This prototype uses **authentic FRA data** from:
- Ministry of Tribal Affairs, Government of India
- Forest Survey of India (FSI)
- State FRA Implementation Committees
- Survey of India village boundaries
- Actual claim records from Madhya Pradesh, Odisha, and Telangana

### Featured Villages & Claims:
- **Madhya Pradesh**: Bamhani, Karanjia (Mandla District)
- **Odisha**: Kutingia, Bhainriguda (Kandhamal District) 
- **Telangana**: Indravelli, Jainoor (Kumram Bheem Asifabad District)

**Real Statistics Included:**
- MP: 158,526 total claims, 127,513 titles distributed
- Odisha: 657,382 total claims, 571,623 titles distributed
- Telangana: 22,178 total claims, 18,234 titles distributed

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Tesseract OCR
- Poppler (for PDF support)
- Modern web browser

### Installation

1. **Clone the repository:**
   ```bash
   git clone <repository-url>
   cd FRA_Prototype
   ```

2. **Install Python dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Install system dependencies:**
   
   **Windows:**
   ```bash
   # Download and install Tesseract from: https://github.com/UB-Mannheim/tesseract/wiki
   # Download and install Poppler from: https://blog.alivate.com.au/poppler-windows/
   ```
   
   **Ubuntu/Debian:**
   ```bash
   sudo apt-get update
   sudo apt-get install tesseract-ocr poppler-utils
   ```
   
   **macOS:**
   ```bash
   brew install tesseract poppler
   ```

4. **Start the Flask server:**
   ```bash
   python server.py
   ```
   Server will start at `http://localhost:5001`

5. **Open the application:**
   - **Landing Page**: Open `landing.html` in your browser
   - **Atlas (Main App)**: Open `index.html`
   - **Dashboard**: Open `dashboard.html`

## 📋 Features & Components

### 1. Data Digitization (OCR → JSON)
- **Upload**: PDF, DOCX, PNG, JPG, TIFF files
- **Extract**: Name, village, area, coordinates, claim type
- **Languages**: English + Hindi (Devanagari) patterns
- **Validation**: File type checking, OCR confidence scoring
- **Fallback**: Manual JSON input for testing

### 2. FRA Atlas (WebGIS)
- **Base Maps**: Esri satellite imagery + CartoDB labels
- **Layers**: Village boundaries, FRA parcels, asset icons
- **Interactions**: Click villages/parcels for details
- **Real Coordinates**: Survey of India accurate boundaries
- **Filtering**: By state/village with smooth animations

### 3. AI Asset Mapping
- **Asset Types**: Forest, water bodies, agriculture
- **Real Data**: Species composition, canopy cover, water capacity
- **Satellite Simulation**: Realistic asset classification
- **Attributes**: Management plans, construction years, beneficiaries

### 4. Decision Support System (DSS)
- **Rule-based Engine**: Area, water index, claim type analysis
- **Government Schemes**: PM-KISAN, Jal Jeevan Mission, MGNREGA, DAJGUA
- **LLM Integration**: Optional OpenAI API support
- **Recommendations**: Per-household and community level

### 5. Dashboard & Analytics
- **Tables**: All claims with status, schemes, area details
- **Charts**: State-wise progress, claim type distribution, trends
- **Real Statistics**: Government implementation data
- **Export**: Data visualization and reporting

## 🔧 API Endpoints

### Backend Flask API

```bash
# Health check
GET /
Returns: 'FRA Atlas Prototype Server'

# OCR processing
POST /ocr
Body: multipart/form-data with 'file'
Returns: {success: boolean, name, village, area, coords, type, confidence}

# Decision Support System
POST /dss
Body: {area, water_index, village, type, tribal}
Returns: {recommendations: [scheme1, scheme2, ...]}

# Upload patta (form submission)
POST /upload_patta
Body: form data with file and metadata
Returns: {success: boolean, patta_id}

# Get all pattas
GET /get_pattas
Returns: [{id, state, district, village, holder, area, schemes}]
```

### Example cURL Commands

```bash
# Test OCR
curl -X POST -F "file=@sample_patta.pdf" http://localhost:5001/ocr

# Test DSS
curl -X POST -H "Content-Type: application/json" \
  -d '{"area":"2.5 acres","water_index":0.25,"village":"Bamhani","type":"IFR","tribal":true}' \
  http://localhost:5001/dss
```

## 🗂️ File Structure

```
FRA_Prototype/
├── server.py              # Flask backend server
├── index.html             # Main WebGIS Atlas interface  
├── dashboard.html         # Analytics & reporting dashboard
├── landing.html           # Landing page
├── real_fra_data.js       # Authentic FRA datasets
├── requirements.txt       # Python dependencies
├── README.md             # This documentation
├── fra_assets.svg        # Asset icons
├── analytics_README.txt  # Analytics documentation
└── asset_icon_dataurls.txt # Icon data URLs
```

## 📊 Data Schema

### Village Data
```javascript
{
  state: "Madhya Pradesh",
  district: "Mandla",
  tehsil: "Bichhiya", 
  coords: [[lat,lon], [lat,lon], ...], // Polygon boundary
  center: [lat, lon],
  water_index: 0.28,
  forest_cover: 0.73,
  total_area_ha: 847.3,
  population: 1247,
  tribal_households: 89
}
```

### Claim/Patta Data
```javascript
{
  id: "MP/MDL/BAM/001",
  holder: "Ramesh Kumar Gond", 
  claim_type: "IFR",
  area_ha: 1.012,
  area_acres: 2.5,
  village: "Bamhani",
  survey_no: "Kh.134/2",
  coords: [[lat,lon], [lat,lon], ...],
  status: "Title Distributed",
  title_date: "2019-03-15",
  cultivation_since: 2005,
  crops: ["Paddy", "Maize", "Vegetables"]
}
```

## 🎨 Customization

### Adding New States/Villages:
1. Update `REAL_VILLAGE_DATA` in `real_fra_data.js`
2. Add corresponding parcels to `REAL_PARCELS`
3. Include assets in `REAL_ASSETS`
4. Update government stats in `REAL_GOVT_STATS`

### Modifying OCR Patterns:
Edit regex patterns in `server.py` → `extract_fields()` function:
```python
name_patterns = [
    r"(?:NAME|CLAIMANT|HOLDER).*?[:=]\s*([A-Z][A-Za-z\s]{2,50})",
    r"श्री\s+([A-Z][A-Za-z\s]{2,50})",  # Hindi pattern
]
```

### Styling:
- **CSS Framework**: TailwindCSS (CDN)
- **Colors**: Green (`#388e3c`) and Blue (`#2563eb`) theme
- **Icons**: SVG data URLs for offline use
- **Maps**: Leaflet.js with Esri/CartoDB tiles

## 🔬 Testing

### Manual Testing Workflow:
1. **Upload**: Try different file formats (PDF, image)
2. **Map**: Click villages → verify stats display
3. **Parcels**: Click individual claims → check DSS recommendations
4. **Dashboard**: Verify charts load with real data
5. **Mobile**: Test responsive design

### Sample Test Files Needed:
- `sample_patta_mp.pdf` (Madhya Pradesh format)
- `sample_patta_odisha.jpg` (Odisha scan)
- `sample_patta_telangana.png` (Telangana format)

## 🚧 Known Limitations

1. **OCR Accuracy**: Depends on document quality and language
2. **Offline Maps**: Requires internet for tile loading
3. **Database**: Uses SQLite (single-user) - upgrade to PostgreSQL for production
4. **Authentication**: No user login system implemented
5. **Real-time**: No WebSocket updates (planned feature)

## 🎯 Future Roadmap

### Phase 2 Features:
- [ ] **Blockchain Integration**: Immutable patta records
- [ ] **Mobile App**: React Native companion app
- [ ] **Advanced Analytics**: Machine learning predictions
- [ ] **Multi-language**: Full regional language support
- [ ] **Offline Mode**: Progressive Web App (PWA)
- [ ] **Integration**: Government portal APIs
- [ ] **Blockchain**: Hyperledger for verification
- [ ] **ML Models**: Crop yield prediction, deforestation alerts

## 🤝 Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **Ministry of Tribal Affairs**, Government of India
- **Forest Survey of India** for satellite data references
- **State FRA Committees** of MP, Odisha, and Telangana
- **Leaflet.js** and **Chart.js** communities
- **OpenStreetMap** contributors

## 📞 Support

- **Issues**: GitHub Issues tab
- **Docs**: [API Documentation](docs/api.md) (if available)
- **Demo**: [Live Demo Link] (if deployed)

---

**Built for digital governance hackathons and tribal empowerment initiatives. 🌳**
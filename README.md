# AdhikarAtlas — FRA (Forest Rights Act) Prototype

**AI-powered FRA Atlas & Decision Support System for transparent, data-driven forest rights monitoring and tribal empowerment.**

---

## Product Requirements Document (PRD)

### 1. Vision & Purpose

AdhikarAtlas digitises paper-based Forest Rights Act (FRA) patta documents, maps them on a WebGIS platform, and provides personalised government-scheme recommendations through a Decision Support System (DSS). Built for hackathons and live demonstrations of digital governance for tribal areas of India.

### 2. Target Users

| Persona | Needs |
|---------|-------|
| **District / Block Officials** | Track FRA implementation progress, view claim status dashboards, identify pending claims |
| **Tribal Communities** | Verify land titles, discover eligible government schemes, access digital records |
| **NGOs & Researchers** | Analyse claim distribution, forest cover, and scheme coverage across states |

### 3. Core Features

#### 3.1 Data Digitisation (OCR → JSON)
- Upload FRA patta documents: PDF, DOCX, TXT, PNG, JPG, TIFF
- AI-powered OCR extracts: claimant name, village, area, GPS coordinates, claim type (IFR / CFR)
- Multi-language pattern matching: English, Hindi (Devanagari), Odia
- Coordinate validation ensures all points fall within India (6°N–37°N, 68°E–97°E)
- Auto-correction fallback: village centre → India centre if coordinates are invalid
- Confidence scoring: High / Medium / Low per extraction

#### 3.2 FRA Atlas (WebGIS)
- Leaflet.js map with Esri satellite imagery + CartoDB labels
- Interactive village boundary polygons and FRA parcel overlays
- State → Village drill-down with smooth fly-to animations
- Click any parcel to trigger personalised DSS recommendations
- Patta upload directly from the atlas control panel
- Legend: Forest / Water / Agriculture / FRA Claims

#### 3.3 Personalised Decision Support System (DSS)
- 10 recommendation categories powered by real parcel & village data:
  1. Crop-specific schemes (Paddy → PM-FBY, Cotton → Tech Mission, Millets → Millets Mission)
  2. Water & irrigation (Jal Jeevan Mission, MGNREGA water conservation)
  3. Community / CFR (CAMPA Funds, eco-tourism, biodiversity payments)
  4. State-specific (MP Kisan Kalyan ₹4K, Odisha KALIA ₹10K, Telangana Rythu Bandhu)
  5. Tribal-specific (TSP, post-matric scholarships)
  6. Forest & NTFP (collection rights, honey mission, carbon credits)
  7. Soil & sustainability (Soil Health Card, organic certification)
  8. Financial inclusion (KCC loans, PM-KISAN FPO)
  9. Market linkage (e-NAM for specific crops)
  10. Emergency support (PM-FASAL weather insurance)
- Live scheme enrichment: scrapes government portals for latest brief descriptions
- Optional LLM summary: Ollama local model generates actionable bullet points
- Priority ranking: top 3 most relevant schemes highlighted

#### 3.4 Dashboard & Analytics
- Summary cards: total claims, titles distributed, area, tribal population
- Real government statistics from Ministry of Tribal Affairs
- Charts (Chart.js): Claims vs Titles by state (bar), claim type (pie), implementation trend (line)
- Claims table with personalised scheme column fetched from DSS API

#### 3.5 Landing Page
- Three.js animated 3D Earth with India highlight
- GSAP scroll-triggered animations and glassmorphism design
- Bilingual support: English ↔ Hindi toggle on every page
- Seamless zoom-in transition from Earth to Atlas view

### 4. Real Data Sources

| Source | Usage |
|--------|-------|
| Ministry of Tribal Affairs, GoI | Claim & title statistics per state |
| Forest Survey of India (FSI) | Forest cover percentages |
| Survey of India | Village boundary coordinates |
| State FRA Implementation Committees | Parcel-level claim records |

**Coverage (6 villages, 3 states):**
- **Madhya Pradesh** — Bamhani, Karanjia (Mandla district)
- **Odisha** — Kutingia, Bhainriguda (Kandhamal district)
- **Telangana** — Indravelli, Jainoor (Kumram Bheem Asifabad district)

**Government statistics snapshot:**
| State | Total Claims | Titles Distributed | Area (ha) |
|-------|--------------|-------------------|-----------|
| Madhya Pradesh | 158,526 | 127,513 | 294,877 |
| Odisha | 657,382 | 571,623 | 448,631 |
| Telangana | 22,178 | 18,234 | 43,567 |

### 5. Technical Requirements

#### 5.1 Coordinate Validation
- Smart parsing of both lat,lon and lon,lat formats
- Bounds-checking against India's geographic bounding box
- Three-tier fallback: extracted coords → village centre → India centre
- Confidence metadata returned with every extraction

#### 5.2 Non-Functional Requirements
| Requirement | Target |
|-------------|--------|
| Response time (OCR) | < 3 s for images, < 5 s for PDFs |
| Uptime | 99 % (deployment platform SLA) |
| Browser support | Chrome, Firefox, Edge (latest 2 versions) |
| Mobile | Responsive layout via TailwindCSS |
| Offline map tiles | Not supported (requires internet) |

### 6. Future Roadmap
- [ ] Blockchain-backed patta records (Hyperledger)
- [ ] React Native mobile companion app
- [ ] ML crop-yield prediction & deforestation alerts
- [ ] Full regional-language OCR (Tamil, Telugu, Odia)
- [ ] Progressive Web App (PWA) offline mode
- [ ] Government portal API integration
- [ ] Advanced satellite analytics (NDVI, forest-cover change)

---

## Quick Start

### Prerequisites
- Python 3.8+
- Modern web browser

Optional (for real OCR instead of demo mode):
- Tesseract OCR
- Poppler (PDF support)

### Installation

```bash
git clone <repository-url>
cd FRA_Prototype
pip install -r requirements.txt
python server.py
```

Server starts at `http://localhost:5001`

### Pages
| URL | Description |
|-----|-------------|
| `/` | Redirects to Landing |
| `/landing` | 3D Earth landing page |
| `/atlas` | WebGIS Atlas + OCR upload + DSS |
| `/dashboard` | Analytics dashboard |
| `/status` | JSON health-check / feature flags |

---

## API Reference

```
GET  /status          → { status, version, features, data, endpoints }
POST /ocr             → multipart file → { success, name, village, area, coords, type, confidence }
POST /dss             → JSON { area, village, type, ... } → { recommendations[], enriched[], llm_summary }
POST /upload_patta    → form file + metadata → { success, patta_id }
GET  /get_pattas      → [{ id, state, district, village, holder, area, schemes, filename }]
GET  /dashboard-stats → { government_stats, parcel_stats, crop_analysis, totals, state_details }
```

---

## File Structure

```
FRA_Prototype/
├── server.py                 # Flask backend (OCR, DSS, data APIs)
├── app.py                    # Production entry point (debug=False)
├── landing.html              # 3D Earth landing page
├── atlas.html                # WebGIS Atlas interface
├── dashboard.html            # Analytics dashboard
├── real_data.json            # Village/parcel/asset data (JSON)
├── real_fra_data.js          # FRA datasets (JS)
├── fra_assets.svg            # Asset SVG icons
├── sample_patta_bamhani.txt  # Sample MP patta for demo
├── sample_patta_kutingia.txt # Sample Odisha patta for demo
├── requirements.txt          # Python dependencies
├── deploy.py                 # Deployment helper script
├── Procfile                  # Heroku process declaration
├── Dockerfile                # Docker container definition
├── docker-compose.yml        # Docker Compose config
├── railway.json              # Railway platform config
├── vercel.json               # Vercel serverless config
├── .gitignore                # Git ignore rules
└── .github/workflows/
    └── deploy.yml            # CI/CD pipeline
```

---

## Deployment

### Railway (Recommended)
1. Push to GitHub
2. Connect repository on [railway.app](https://railway.app)
3. Auto-deploys on push

### Docker
```bash
docker-compose up -d
# Access at http://localhost:5001
```

### Heroku
```bash
heroku create your-app-name
git push heroku main
```

### Environment Variables
- `FLASK_ENV=production`
- `PORT=5001`
- `OLLAMA_URL` (optional, for LLM summaries)
- `OLLAMA_MODEL` (optional, default `llama3.1:8b`)

---

## Data Schema

### Village
```json
{
  "state": "Madhya Pradesh",
  "district": "Mandla",
  "tehsil": "Bichhiya",
  "coords": [[lat,lon], ...],
  "center": [lat, lon],
  "water_index": 0.28,
  "forest_cover": 0.73,
  "total_area_ha": 847.3,
  "population": 1247,
  "tribal_households": 89
}
```

### Parcel / Claim
```json
{
  "id": "MP/MDL/BAM/001",
  "holder": "Ramesh Kumar Gond",
  "claim_type": "IFR",
  "area_acres": 2.5,
  "village": "Bamhani",
  "survey_no": "Kh.134/2",
  "coords": [[lat,lon], ...],
  "status": "Title Distributed",
  "title_date": "2019-03-15",
  "crops": ["Paddy", "Maize", "Vegetables"]
}
```

---

## Known Limitations
1. OCR accuracy depends on document quality; demo mode uses pattern-matched mock OCR
2. Map tiles require internet connectivity
3. SQLite database — single-user; upgrade to PostgreSQL for production
4. No authentication / user-login system
5. No real-time WebSocket updates

---

## License
MIT — see [LICENSE](LICENSE)

## Acknowledgments
- Ministry of Tribal Affairs, Government of India
- Forest Survey of India
- State FRA Committees (MP, Odisha, Telangana)
- Leaflet.js, Chart.js, Three.js, GSAP communities
- OpenStreetMap contributors

---

**Built for digital governance hackathons and tribal empowerment initiatives. 🌳**
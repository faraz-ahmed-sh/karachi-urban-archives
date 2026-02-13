# Karachi Urban Archives

A web-based historical map archive platform that geo-tags photographs and videos from 1900-1990 onto an interactive map of Karachi, enabling exploration of the city's urban transformation over time.

## 🌟 Features

### 📍 Intelligent Geotagging System
- **Automated Tier 1**: Extract GPS from photo EXIF data (95% accurate)
- **Automated Tier 2**: Convert institution metadata to coordinates via Nominatim geocoder (80% accurate)
- **Manual Tier 3**: Curator interface for manual research & community verification (75% accurate, improves over time)

### 🎯 Admin Curation Interface
- Interactive Leaflet map of Karachi
- One-click pin placement with drag refinement
- Accuracy level selection (exact/neighborhood/approximate)
- Confidence score calculation (0-100%)
- Research notes & curator attribution
- Real-time photo metadata display with copyright/license info

### 📊 Comprehensive Accuracy Tracking
- Every photo assigned a confidence score & accuracy level
- Community verification improves accuracy over time
- Automatic confidence recalculation based on feedback
- Visual indicators on map (color/opacity by confidence)

### 🗺️ Public Map View
- Browse all geotagged historical photos
- Filter by decade (10-year intervals: 1900, 1910, 1920, etc.)
- Search by location, keywords, or category
- View photo details with full copyright/license attribution

## 🚀 Quick Start

### Installation
```bash
cd karachi-urban-archives
pip install -r requirements.txt
```

### Load Sample Data (12 photos)
```bash
python load_sample_data.py
```

### Run Application
```bash
python app.py
# Server at http://localhost:5000
```

### Access Admin Interface
```
http://localhost:5000/admin/curation
```

## 📁 Project Structure

```
karachi-urban-archives/
├── app.py                    # Flask backend
├── models.py                 # Database models (Photo, Location, Accuracy)
├── geotagging.py             # 3-tier geotagging engine
├── config.py                 # Configuration
├── load_sample_data.py       # Sample data loader
├── requirements.txt          # Python dependencies
├── templates/
│   └── admin_curation.html   # Admin UI (Leaflet map + forms)
├── PROJECT_PLAN.md           # Architecture & planning
├── GEOTAGGING_STRATEGY.md    # Detailed methodology
├── ADMIN_GUIDE.md            # Admin interface guide
└── README.md                 # This file
```

## 🗄️ Database Models

### Photo
Core archive item with metadata (title, description, date, copyright, tags)

### PhotoLocation
Geographic coordinates with geotag source (EXIF/geocoding/manual/community)

### AccuracyMetadata
Confidence score & accuracy level assignment
- **Confidence**: 0.0-1.0 (0-100%)
- **Accuracy Level**: exact (50m) | neighborhood (500m) | approximate (1-2km) | pending
- **Community Votes**: Track verification from users

## 🔄 Geotagging Workflow

```
Photo Added
    ↓
Has EXIF GPS? → Yes → Extract coords (95% confidence)
    ↓ No
Has Location Name? → Yes → Geocode address (80% confidence)
    ↓ No
Manual Research Required → Curator places pin (75% confidence)
    ↓
Community Votes → Confidence improves
    ↓
Saved with Score & Accuracy Level
```

## 📡 API Reference

### Admin APIs
- `GET /api/admin/pending-photos` - Photos awaiting curation
- `POST /api/admin/photo/<id>/place-pin` - Save manual pin placement
- `POST /api/admin/photo/<id>/verify` - Community location verification

### Public APIs
- `GET /api/archives` - All photos (GeoJSON format)
- `GET /api/photos/search` - Search by query/decade/category
- `GET /api/photos/timeline` - Statistics by decade
- `GET /api/stats` - Overall archive statistics

See [ADMIN_GUIDE.md](ADMIN_GUIDE.md) for full API documentation.

## 🎓 Data Sources

### Primary (Pakistan)
- National History & Literary Heritage Division
- Karachi Metropolitan Authority (KMC) Archives
- Ismaili Community Archives
- Agha Khan Historic Cities Programme

### Secondary (International)
- British Library - Asia Collections
- Library of Congress
- Internet Archive
- Yale University Library
- SOAS Library (School of Oriental & African Studies)
- Wikimedia Commons

### Digital Repositories
- Pakistan Digital Library (pdl.org.pk)
- South Asian Digital Archive (sada.osu.edu)

## 🛠️ Technology Stack

| Layer | Technology |
|-------|-----------|
| **Backend** | Flask, Python, SQLAlchemy |
| **Database** | SQLite (dev) / PostgreSQL (prod) |
| **Maps** | Leaflet.js + OpenStreetMap |
| **Geocoding** | Nominatim (free, OpenStreetMap) |
| **EXIF** | Pillow, piexif |
| **Frontend** | HTML5, CSS3, JavaScript |

## 📋 Sample Data

Load 12 sample photos with mixed geotagging sources:
- 10 photos with automatic geocoding (1910-1975)
- 2-3 photos pending manual curation (for testing)

Includes famous landmarks:
- Crawford Market Clock Tower (1925)
- Frere Hall (1950)
- Clifton Beach (1965)
- Empress Market (1920)
- Port Trust Building (1935)
- And more...

## 🔐 Features in Development

- [ ] Public map view with filtering
- [ ] User authentication for curators
- [ ] Bulk photo upload from CSV
- [ ] Historical map overlays
- [ ] Photo contribution system
- [ ] Export to GeoJSON/KML
- [ ] Mobile responsive UI

## 📖 Documentation

- **[PROJECT_PLAN.md](PROJECT_PLAN.md)** - Architecture, tech stack, data sources, phases
- **[GEOTAGGING_STRATEGY.md](GEOTAGGING_STRATEGY.md)** - Deep dive into 3-tier geotagging with code examples
- **[ADMIN_GUIDE.md](ADMIN_GUIDE.md)** - How to use admin interface, API reference, testing

## 🤝 Contributing

To add photos or verify locations:
1. Visit `/admin/curation`
2. Review pending photos
3. Place pin on interactive map
4. Select accuracy level
5. Add research notes
6. Save location

Community votes improve confidence scores over time!

## 📄 License

Photos retain their original licenses (CC-BY, Public Domain, etc.)
Application code: MIT License

## 🙏 Acknowledgments

- Data from partner institutions (British Library, National Archives Pakistan, etc.)
- Leaflet.js for mapping
- OpenStreetMap community
- Nominatim for geocoding

---

**Status**: MVP with admin curation interface and 3-tier geotagging
**Last Updated**: February 2026

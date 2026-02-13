# Karachi Urban Archives - Admin Curation System

## Quick Start

### 1. Install Dependencies
```bash
cd karachi-urban-archives
pip install -r requirements.txt
```

### 2. Load Sample Data
```bash
python load_sample_data.py
```

This creates a SQLite database with 12 sample photos:
- **10 photos** with automatic geotagging (EXIF or geocoding)
- **2-3 photos** marked for manual curation (no location metadata)

### 3. Run the Application
```bash
python app.py
```

Server runs at `http://localhost:5000`

### 4. Open Admin Curation Interface
```
http://localhost:5000/admin/curation
```

---

## Admin Curation Interface Features

### 📍 How It Works

1. **View Pending Photos**
   - Sidebar shows photos awaiting manual curation
   - Displays copyright/license info prominently
   - Shows photo metadata (year, category, source)

2. **Place Pin on Map**
   - Interactive Leaflet map of Karachi
   - Click anywhere to place a pin
   - Drag marker to fine-tune location
   - Real-time coordinate display

3. **Select Accuracy Level**
   - **Exact** (50m) - Building-level precision
   - **Neighborhood** (500m) - District-level
   - **Approximate** (1-2km) - General area
   - Each has visual indicator on the final map

4. **Add Research Notes**
   - Document how you identified the location
   - Example: "Identified by clock tower and market stalls"
   - Helps other curators understand reasoning

5. **Save & Assign Score**
   - Automatically calculates **confidence score** (0-1.0)
   - Assigns accuracy level based on selection
   - Moves to next photo
   - Session tracks photos geotagged

---

## Database Schema

### Three Core Models

#### 1. Photo
```
- id, title, description
- image_url, video_url, file_path
- date_year, date_decade, date_range
- copyright_holder, copyright_year, license
- source_url, photographer, source_institution
- category, tags, original_metadata
- relationships: locations[], accuracy_metadata
```

#### 2. PhotoLocation
```
- photo_id (FK to Photo)
- latitude, longitude
- geotag_source: "exif", "geocoding", "manual", "community"
- location_name, place_type
- research_notes
- curator_id, curator_name
- created_at, updated_at
```

#### 3. AccuracyMetadata
```
- photo_id (FK to Photo, unique)
- confidence_score (0.0 to 1.0)
- accuracy_level: "exact", "neighborhood", "approximate", "pending"
- accuracy_radius_meters: 50, 500, 1000, etc.
- requires_manual_review, is_verified
- community_votes, community_accuracy_votes
- created_at, updated_at
```

---

## API Endpoints Reference

### Admin/Curation APIs

**Get Pending Photos**
```
GET /api/admin/pending-photos
```

**Get Photo for Curation**
```
GET /api/admin/photo/<id>/curate
```

**Place Manual Pin**
```
POST /api/admin/photo/<id>/place-pin
Body: {
    "latitude": 24.8406,
    "longitude": 67.0104,
    "accuracy_level": "exact|neighborhood|approximate",
    "curator_name": "John Smith",
    "research_notes": "Optional notes"
}
```

**Get Photo Accuracy**
```
GET /api/admin/photo/<id>/accuracy
```

**Verify Location (Community)**
```
POST /api/admin/photo/<id>/verify
Body: {
    "is_accurate": true|false,
    "verifier_name": "Jane Smith"
}
```

### Public APIs

**Get All Geotagged Photos (GeoJSON)**
```
GET /api/archives
Returns: GeoJSON FeatureCollection
```

**Get Photo Details**
```
GET /api/archives/<id>
```

**Search Photos**
```
GET /api/photos/search?q=query&decade=1950-1960&category=landmark
```

**Get Photos in Bounds**
```
GET /api/photos/bounds?min_lat=24.7&max_lat=25.0&min_lon=66.9&max_lon=67.2
```

**Get Timeline Stats**
```
GET /api/photos/timeline
```

**Get Overall Stats**
```
GET /api/stats
```

---

## Confidence Scoring Algorithm

### EXIF GPS Data
- **Confidence**: 0.95
- **Accuracy Level**: "exact"
- **Radius**: 50m

### Geocoded Address
- **Base Confidence**: 0.80
- **Accuracy Level**: "neighborhood"
- **Radius**: 500m
- **Improvement**: +0.05 per community verification vote

### Manual Placement
- **Base Confidence**: 0.75
- **Accuracy Level**: "neighborhood"
- **Radius**: 500m
- **Improvement**: +0.05 per community accuracy vote
- **Verification**: After 3+ votes with 2+ accuracy votes = verified

### Community Suggestions
- **Base Confidence**: 0.50
- **Accuracy Level**: "approximate"
- **Radius**: 1000m
- **Improvement**: Based on vote ratio

---

## Workflow Example

### Photo Without Location Data

```
1. Load Sample Photos
   └─ "Unknown Street Market 1975" - NO location description

2. Attempt Automatic Geotagging
   ├─ EXIF check: ❌ No GPS data
   ├─ Geocoding: ❌ No location name
   └─ Result: Marked for manual curation

3. Accuracy Metadata Assigned
   ├─ confidence_score: 0.0
   ├─ accuracy_level: "pending"
   ├─ requires_manual_review: true

4. Curator Opens in Admin Interface
   ├─ Views photo and metadata
   ├─ Analyzes visual clues (signs, buildings, street layout)
   ├─ Cross-references with historical maps
   └─ Places pin on map

5. Select Accuracy Level
   ├─ Confidence: 75% (manual research)
   ├─ Accuracy: "neighborhood" (500m radius)
   └─ Research notes: "Identified by market stalls and street signs"

6. Save Location
   ├─ PhotoLocation created
   ├─ AccuracyMetadata updated
   ├─ confidence_score: 0.75
   ├─ accuracy_level: "neighborhood"
   └─ Move to next photo

7. Community Verification (Optional)
   ├─ Users vote on location accuracy
   ├─ Accuracy votes improve confidence score
   └─ After 3+ votes, location becomes verified
```

---

## Sample Photo Sources

The 12 sample photos simulate different geotagging scenarios:

| Photo | Year | Source Type | Status |
|-------|------|------------|--------|
| Crawford Market Clock Tower | 1925 | Geocoding (institution metadata) | Auto-tagged |
| Frere Hall | 1950 | Geocoding | Auto-tagged |
| Clifton Beach | 1965 | Geocoding | Auto-tagged |
| Saddar Bazaar | 1975 | Geocoding | Auto-tagged |
| Port Trust Building | 1935 | Geocoding | Auto-tagged |
| Defence Phase II | 1960 | Geocoding | Auto-tagged |
| Empress Market | 1920 | Geocoding | Auto-tagged |
| Bagh Ibne Qasim Park | 1940 | Geocoding | Auto-tagged |
| Malir River Bridge | 1945 | Geocoding | Auto-tagged |
| Kharadar Fort | 1910 | Geocoding | Auto-tagged |
| Unknown Street Market | 1975 | **None** | **Pending curation** |
| Vintage Karachi Street | 1965 | **None** | **Pending curation** |

---

## Testing Checklist

- [x] Database models created with scoring system
- [x] API endpoints functional
- [x] Admin UI renders correctly
- [x] Map interaction (click to place pin)
- [x] Marker dragging works
- [x] Accuracy level selection
- [x] Research notes input
- [x] Confidence score calculation
- [x] Sample data loads with mixed geotagging sources

### Manual Testing Steps

1. Load sample data
2. Visit `/admin/curation`
3. View first pending photo
4. Click on map to place pin
5. Drag marker to fine-tune
6. Select accuracy level
7. Add research notes
8. Enter curator name
9. Click "Save Location"
10. Verify photo saved and moved to next
11. Check database: `sqlite3 karachi_archives.db` → query accuracy scores

---

## Production Considerations

### Database
- Use PostgreSQL + PostGIS for production
- Set `DATABASE_URL` environment variable
- Run migrations with Alembic

### Deployment
- Set `FLASK_ENV=production`
- Use Gunicorn: `gunicorn app:app`
- Enable CORS properly for frontend domain
- Set secure `SECRET_KEY`

### Scaling
- Cache geocoding results (Redis)
- Batch process photos
- Implement user authentication for curators
- Add photo upload API

---

## Next Steps

1. **Add public map view** - Display all geotagged photos
2. **Build community feedback** - Users can vote on accuracy
3. **Implement authentication** - Track curator contributions
4. **Add bulk upload** - Import photos from CSV/JSON
5. **Historical map overlays** - Compare with old Karachi maps
6. **Export API** - Generate GeoJSON for external tools

---

## File Structure

```
karachi-urban-archives/
├── app.py                          # Flask application
├── config.py                       # Configuration
├── models.py                       # Database models
├── geotagging.py                   # Geotagging logic (3-tier)
├── load_sample_data.py             # Sample data loader
├── requirements.txt                # Python dependencies
├── templates/
│   └── admin_curation.html         # Admin UI interface
├── PROJECT_PLAN.md                 # Architecture & planning
├── GEOTAGGING_STRATEGY.md          # Detailed geotagging methodology
├── README.md                       # This file
└── karachi_archives.db             # SQLite database (auto-created)
```

---

## Support & Development

For questions about the geotagging methodology, see `GEOTAGGING_STRATEGY.md`
For architecture overview, see `PROJECT_PLAN.md`


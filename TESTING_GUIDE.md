# Testing the Karachi Urban Archives Curation System

## Step-by-Step Testing Guide

### 1. Initial Setup

```bash
# Install dependencies
pip install -r requirements.txt

# Load sample data (creates database with 12 photos)
python load_sample_data.py
```

Expected output:
```
Loading sample photo data...
  [1/12] Crawford Market Clock Tower
      Source: geocoding
      Confidence: 0.80 | Level: neighborhood
  ...
  [12/12] Colonial Building Detail 1930
      Source: pending_manual_research
      Confidence: 0.00 | Level: pending

Stats:
  Total photos: 12
  Geotagged: 10
  Pending manual curation: 2
  Geotagging rate: 83.3%
```

### 2. Start Flask App

```bash
python app.py
```

Expected output:
```
 * Serving Flask app 'app'
 * Debug mode: on
 * Running on http://127.0.0.1:5000
```

### 3. Test Health Endpoint

```bash
curl http://localhost:5000/health
```

Expected response:
```json
{"status":"ok","timestamp":"2026-02-13T..."}
```

### 4. Test Stats Endpoint

```bash
curl http://localhost:5000/api/stats
```

Expected response:
```json
{
  "total_photos": 12,
  "geotagged_photos": 10,
  "verified_photos": 0,
  "pending_curation": 2,
  "geotagging_percentage": 83.3
}
```

### 5. Get Pending Photos

```bash
curl http://localhost:5000/api/admin/pending-photos
```

Expected response: 2-3 photos marked for manual curation

### 6. Open Admin Curation Interface

Navigate to: `http://localhost:5000/admin/curation`

Expected:
- Sidebar showing "Photos Pending: 2-3"
- Left sidebar with first pending photo
- Right side with interactive Leaflet map of Karachi
- Photo showing "Unknown Street Market 1975"

### 7. Test Manual Pin Placement

**In the browser interface:**

1. **Click on the map** in an area you think the photo was taken
   - A red marker should appear
   - Coordinates display below the map
   - Selected location shows coordinates

2. **Drag the marker** to refine location
   - Marker should move smoothly
   - Coordinates update in real-time

3. **Select accuracy level**
   - Choose: "Exact (50m)", "Neighborhood (500m)", or "Approximate (1-2km)"

4. **Enter research notes** (optional)
   - Example: "Based on visible market stalls and street signs"

5. **Enter curator name**
   - Example: "Ahmed Khan"

6. **Click "Save Location"**
   - Should show green success message
   - Photo should change to next pending photo
   - Confidence score displayed (e.g., "0.75")

### 8. Test Via API

```bash
# Place manual pin for photo 11 (first pending photo)
curl -X POST http://localhost:5000/api/admin/photo/11/place-pin \
  -H "Content-Type: application/json" \
  -d '{
    "latitude": 24.8406,
    "longitude": 67.0104,
    "accuracy_level": "neighborhood",
    "curator_name": "Test Curator",
    "research_notes": "Identified by distinctive architecture"
  }'
```

Expected response:
```json
{
  "status": "success",
  "photo_id": 11,
  "latitude": 24.8406,
  "longitude": 67.0104,
  "accuracy_level": "neighborhood",
  "confidence_score": 0.75
}
```

### 9. Check Accuracy Metadata

```bash
curl http://localhost:5000/api/admin/photo/11/accuracy
```

Expected response:
```json
{
  "id": 11,
  "photo_id": 11,
  "confidence_score": 0.75,
  "accuracy_level": "neighborhood",
  "accuracy_radius_meters": 500,
  "requires_manual_review": false,
  "is_verified": false,
  "verification_notes": null,
  "community_votes": 0,
  "community_accuracy_votes": 0,
  "created_at": "2026-02-13T..."
}
```

### 10. Test Community Verification

```bash
# Community member votes that location is correct
curl -X POST http://localhost:5000/api/admin/photo/11/verify \
  -H "Content-Type: application/json" \
  -d '{
    "is_accurate": true,
    "verifier_name": "Jane Smith"
  }'
```

Expected response:
```json
{
  "status": "verified",
  "community_votes": 1,
  "confidence_score": 0.8,
  "is_verified": false
}
```

### 11. Get All Geotagged Photos (GeoJSON)

```bash
curl http://localhost:5000/api/archives | python -m json.tool
```

Expected response: GeoJSON FeatureCollection with map markers

### 12. Search Photos

```bash
# Search by keyword
curl "http://localhost:5000/api/photos/search?q=market"

# Filter by decade
curl "http://localhost:5000/api/photos/search?decade=1920-1930"

# Filter by category
curl "http://localhost:5000/api/photos/search?category=landmark"
```

### 13. Get Timeline Statistics

```bash
curl http://localhost:5000/api/photos/timeline
```

Expected response:
```json
{
  "timeline": [
    {"decade": "1900-1910", "count": 1},
    {"decade": "1910-1920", "count": 1},
    ...
  ],
  "total": 12
}
```

### 14. Database Inspection

Check SQLite database directly:

```bash
# View all photos
sqlite3 karachi_archives.db "SELECT id, title, date_year FROM photos LIMIT 5;"

# View locations
sqlite3 karachi_archives.db "SELECT photo_id, latitude, longitude, accuracy_level FROM photo_locations LIMIT 5;"

# View accuracy scores
sqlite3 karachi_archives.db "SELECT photo_id, confidence_score, accuracy_level, requires_manual_review FROM accuracy_metadata;"
```

## Verification Checklist

### Backend
- [ ] Flask app runs without errors
- [ ] Database created successfully
- [ ] 12 sample photos loaded
- [ ] 10 photos auto-geotagged
- [ ] 2-3 photos pending manual review
- [ ] All API endpoints return valid responses
- [ ] Confidence scores calculated correctly
- [ ] Accuracy levels assigned properly

### Admin Interface
- [ ] Page loads at `/admin/curation`
- [ ] Sidebar shows pending photos count
- [ ] Map displays Karachi (zoom level 12)
- [ ] Click on map places a red marker
- [ ] Marker is draggable
- [ ] Coordinates update in real-time
- [ ] Accuracy level radio buttons work
- [ ] Research notes textarea editable
- [ ] Curator name input accepts text
- [ ] Submit button saves location
- [ ] Success message appears after save
- [ ] Next photo loads automatically

### Data Integrity
- [ ] All photos have copyright/license info displayed
- [ ] Confidence scores between 0-1.0
- [ ] Accuracy levels are valid (exact/neighborhood/approximate/pending)
- [ ] Geotag sources documented (exif/geocoding/manual)
- [ ] Curator name saved with location
- [ ] Research notes preserved

### Edge Cases
- [ ] Can skip a photo (move to next)
- [ ] Cannot save without placing pin
- [ ] Cannot save without selecting accuracy level
- [ ] Handles map clicks outside Karachi bounds
- [ ] Handles rapid clicks gracefully

## Performance Metrics

- API response time: < 100ms
- Admin interface load: < 500ms
- Map interaction: Smooth, no lag
- Database queries: No N+1 problems
- Photo metadata display: Instant

## Known Limitations (for future improvement)

- No user authentication (demo mode)
- SQLite single-threaded (use PostgreSQL in production)
- Static sample photos (no real image uploads yet)
- No bulk import (planned for Phase 2)
- No mobile optimization (planned for Phase 3)

## Troubleshooting

### Issue: "Address already in use" error
```bash
# Port 5000 in use, try different port
python app.py --port 5001
```

### Issue: ImportError for PIL or piexif
```bash
# Reinstall requirements
pip install --upgrade -r requirements.txt
```

### Issue: Database already exists
```bash
# Delete old database and reload
rm karachi_archives.db
python load_sample_data.py
```

### Issue: Map doesn't load
- Check browser console for errors (F12)
- Ensure internet connection (Leaflet loads from CDN)
- Try different browser

## Success Criteria

✅ System is working correctly when:
1. All 12 sample photos load
2. 83% automatically geotagged
3. Pending photos show in admin interface
4. Manual pins place correctly on map
5. Confidence scores calculated (0.75-0.95 for manual)
6. Accuracy levels assigned consistently
7. All APIs respond with valid JSON
8. No console errors in browser
9. Database saves all changes
10. Community verification updates scores

---

**Last Updated**: February 2026
**Test Database**: karachi_archives.db
**Sample Photos**: 12 (mixed sources)
**Expected Geotag Rate**: 83.3%

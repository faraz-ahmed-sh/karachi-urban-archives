# Geotagging Strategy - Detailed Explanation

## How I'll Geotag Photos for the Karachi Urban Archives

I use a **pragmatic 3-tier approach** that balances automation, accuracy, and scalability:

---

## **Tier 1: Automated EXIF Extraction (20-30% coverage)**

### What it does
Modern photos often contain GPS coordinates embedded in their metadata (EXIF data). I'll automatically extract these using Python.

### Python Implementation
```python
from PIL import Image
from PIL.Image import Exif

def extract_gps_from_exif(image_path):
    image = Image.open(image_path)
    exif_data = image.getexif()
    
    if exif_data.get(0x8825):  # GPS IFD tag
        gps_ifd = exif_data.get_ifd(0x8825)
        lat = gps_ifd.get(0x0002)  # Latitude
        lon = gps_ifd.get(0x0004)  # Longitude
        return convert_dms_to_decimal(lat, lon)
    return None
```

### Limitations
- Mostly works for photos from 1960-1990 with metadata
- Historical photos pre-1960 rarely have GPS data
- **Confidence**: 95%+ accuracy when available

---

## **Tier 2: Institution Metadata + Geocoding (50-60% coverage)**

### What it does
Archives provide text descriptions like "Crawford Market, Saddar, Karachi, Pakistan, 1925". I convert these addresses to coordinates using **Nominatim** (OpenStreetMap's free geocoder).

### Implementation
```python
from geopy.geocoders import Nominatim
from geopy.exc import GeocoderTimedOut

geocoder = Nominatim(user_agent="karachi_urban_archives")

def geocode_location(location_description):
    try:
        location = geocoder.geocode(location_description, timeout=10)
        if location:
            return {
                "latitude": location.latitude,
                "longitude": location.longitude,
                "accuracy": "high",
                "raw_address": location.address
            }
    except GeocoderTimedOut:
        return None

# Example usage
result = geocode_location("Crawford Market, Karachi, Pakistan")
# Returns: {"latitude": 24.8406, "longitude": 67.0104, ...}
```

### Reverse Geocoding for Validation
```python
def validate_coordinates(lat, lon):
    """Ensure coordinates are actually in Karachi"""
    location = geocoder.reverse(f"{lat}, {lon}", language='en')
    if "Karachi" in location.address:
        return True, location.address
    return False, "Not in Karachi"
```

### Smart Confidence Scoring
```python
def calculate_confidence(geocoded_result):
    confidence = 0.5  # Base score
    
    # Landmarks get higher confidence
    if "market" in geocoded_result["raw_address"].lower():
        confidence += 0.2
    
    # Exact street addresses highest confidence  
    if geocoded_result.get("confidence_level") == "exact":
        confidence += 0.3
    
    return min(confidence, 0.95)  # Cap at 95%
```

### Limitations
- Depends on archive providing location names
- Historical street names may have changed (handled via mapping table)
- **Confidence**: 75-85% accuracy

---

## **Tier 3: Manual Research + Community Verification (10-20% coverage)**

### What it does
For photos without location data, I:
1. Analyze visual landmarks (buildings, signs, architecture)
2. Cross-reference with historical maps of Karachi
3. Create a curator admin interface for manual placement
4. Allow community to suggest corrections

### Visual Analysis Example
```python
def analyze_photo_clues(image_path):
    """
    Identify potential landmarks from photo:
    - Look for visible text/signs
    - Architectural style analysis
    - Landscape features
    """
    clues = {
        "visible_text": extract_text_from_image(image_path),  # OCR
        "architecture_era": classify_building_style(image_path),
        "street_layout": detect_urban_features(image_path),
        "vegetation": identify_geographic_indicators(image_path)
    }
    return clues
```

### Admin Interface for Manual Georeferencing
```python
# Flask backend for curator interface
@app.route('/api/admin/georeference-photo', methods=['POST'])
def manual_georeference():
    data = request.json
    photo_id = data['photo_id']
    lat = data['latitude']
    lon = data['longitude']
    accuracy_level = data['accuracy']  # "exact", "neighborhood", "approximate"
    research_notes = data['research_notes']
    
    # Save with curator attribution
    update_photo_location(
        photo_id=photo_id,
        location={"latitude": lat, "longitude": lon},
        accuracy=accuracy_level,
        geotag_source="manual_research",
        curator=current_user.id,
        research_notes=research_notes,
        confidence_score=0.75  # Manual research = 75% by default
    )
    return {"status": "success"}
```

### Community Verification System
```python
@app.route('/api/verify-location/<photo_id>', methods=['POST'])
def verify_location(photo_id):
    """Allow experts/community to vote on location accuracy"""
    data = request.json
    accuracy_vote = data['is_accurate']  # True/False
    
    # Update confidence score based on votes
    photo = Photo.get(photo_id)
    if accuracy_vote:
        photo.confidence_score = min(photo.confidence_score + 0.05, 0.99)
    else:
        photo.confidence_score = max(photo.confidence_score - 0.10, 0.5)
    
    photo.save()
    return {"updated_confidence": photo.confidence_score}
```

### Database Schema for Accuracy Tracking
```sql
CREATE TABLE photo_locations (
    id SERIAL PRIMARY KEY,
    photo_id INTEGER REFERENCES photos(id),
    latitude DECIMAL(10, 8),
    longitude DECIMAL(11, 8),
    accuracy_level VARCHAR(20),  -- "exact", "neighborhood", "approximate"
    geotag_source VARCHAR(20),   -- "exif", "institution", "manual", "community"
    confidence_score DECIMAL(3, 2),  -- 0.0 to 1.0
    curator_id INTEGER REFERENCES users(id),
    research_notes TEXT,
    community_votes INTEGER DEFAULT 0,
    community_accuracy_votes INTEGER DEFAULT 0,
    created_at TIMESTAMP,
    updated_at TIMESTAMP
);
```

### Limitations
- Time-intensive for large archives
- Requires expertise in Karachi's history and geography
- **Confidence**: 60-80% accuracy initially, improves with community verification

---

## **Overall Workflow**

```
┌─────────────────────────────────┐
│ New Photo Added to Archive      │
└────────────┬────────────────────┘
             │
             ▼
      ┌──────────────┐
      │ Has EXIF GPS?│ ──Yes──> Extract Coordinates (95% confidence)
      └──────┬───────┘
             │ No
             ▼
    ┌────────────────────┐
    │ Has Location Name? │ ──Yes──> Geocode with Nominatim (75-85% confidence)
    └────────┬───────────┘
             │ No
             ▼
    ┌────────────────────────────┐
    │ Flag for Manual Research   │
    │ - Curator analyzes photo   │
    │ - Cross-references maps    │
    │ - Places pin on map        │
    │ - Community verifies       │ ──> 60-80% confidence (improves over time)
    └────────────────────────────┘
```

---

## **Implementation Priority for MVP**

1. **Start with Tier 1 + Tier 2** (80% coverage)
   - Build 20 sample photos with EXIF or institution metadata
   - Fast implementation, high confidence

2. **Add Tier 3 for remaining 20%**
   - Build curator admin panel
   - Start manual research on 5-10 challenging historical photos
   - Enable community feedback

3. **Scale Phase**
   - Expand community verification
   - Build historical map overlay tools
   - Add OCR for visible text in photos

---

## **Key Libraries & Tools**

| Task | Library/Tool |
|------|-------------|
| EXIF extraction | PIL/Pillow, piexif |
| Geocoding | GeoPy (Nominatim) |
| Map analysis | OpenCV, PIL (for landmark detection) |
| Admin interface | Flask, React forms |
| Database | PostgreSQL + PostGIS |
| Caching | Redis (for frequent geocoding) |
| OCR (future) | Tesseract, EasyOCR |

---

## **Example: Complete Photo Geotagging Pipeline**

```python
class PhotoGeotagging:
    def geotag_photo(self, photo_metadata):
        # Step 1: Try EXIF
        exif_location = self.extract_exif_gps(photo_metadata['file_path'])
        if exif_location:
            return {
                "latitude": exif_location['lat'],
                "longitude": exif_location['lon'],
                "source": "exif",
                "confidence": 0.95
            }
        
        # Step 2: Try institution metadata
        if photo_metadata.get('location_description'):
            geocoded = self.geocode_location(photo_metadata['location_description'])
            if geocoded:
                return {
                    "latitude": geocoded['latitude'],
                    "longitude": geocoded['longitude'],
                    "source": "geocoding",
                    "confidence": self.calculate_confidence(geocoded)
                }
        
        # Step 3: Flag for manual research
        return {
            "latitude": None,
            "longitude": None,
            "source": "pending_manual_research",
            "confidence": 0.0,
            "status": "awaiting_curator"
        }
```

---

## **Success Metrics**

- ✅ 80%+ of photos geotagged automatically (Tier 1 + 2)
- ✅ Average confidence score > 0.75
- ✅ Sub-50m accuracy for "exact" tagged photos
- ✅ Community contributions improve accuracy over time
- ✅ Admin can add 5-10 manually researched photos per day


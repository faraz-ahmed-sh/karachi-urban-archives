# Karachi Urban Archives - Project Plan

## 1. Project Overview
A web-based historical map archive platform that geo-tags photographs and videos from 1900-1990 onto an interactive map of Karachi, enabling users to explore the city's urban transformation over time.

---

## 2. Frontend Architecture

### Tech Stack
- **Framework**: React.js or Vue.js with Vite (modern, lightweight)
- **Mapping Library**: Leaflet.js + OpenStreetMap
- **Styling**: Tailwind CSS
- **State Management**: Context API or Pinia (simple data flows)

### Key Pages & Components
1. **Interactive Map View**
   - Leaflet-based map centered on Karachi
   - Clustered markers for photo locations
   - **Decade-based Timeline Slider (1900, 1910, 1920, ... 1990)**
     - 10-year intervals for better historical context grouping
     - Snap-to-decade functionality
     - Visual indicators showing photo density per decade
   - Filter by decade/category

2. **Photo/Video Detail Modal**
   - Image viewer with zoom
   - Metadata display (date, location, source, description)
   - **Prominent Copyright & Attribution Section:**
     - © Copyright holder name and year
     - License type (CC-BY, Public Domain, etc.)
     - Full source URL with link
     - Photographer/creator name
     - Usage rights and restrictions
     - "How to cite" section for academic use
   - Related images in same area/decade
   - Share functionality

3. **Timeline Explorer**
   - Decade-based filter view
   - Gallery grid view with thumbnails
   - Sorting by date, location, category

4. **Archive Browse**
   - Search by location name, decade, keywords
   - Advanced filters (building type, architecture style, etc.)

5. **About & Sources Page**
   - Project methodology
   - Data source attribution
   - Contributing guidelines

---

## 3. Backend Architecture

### Tech Stack
- **Framework**: Flask or FastAPI (lightweight, Python-based)
- **Database**: PostgreSQL with PostGIS extension (geographic data support)
- **Storage**: AWS S3 or local file storage for images/videos
- **API**: RESTful API with JSON responses

### Core Data Models
```
Archive Item
├── id, title, description
├── image_url, video_url
├── date (year/decade)
├── location (latitude, longitude)
├── source, source_url, attribution
├── category (residential, commercial, infrastructure, etc.)
└── tags, metadata

Collection/Series
├── name, theme
└── items (related archives)

User Contribution (optional future feature)
├── submitted_photo
├── suggested_location
├── metadata
└── verification_status
```

### API Endpoints
- `GET /api/archives` - List all archives with pagination
- `GET /api/archives/:id` - Get single archive details
- `GET /api/archives/search` - Search & filter (decade, location, keywords)
- `GET /api/archives/bounds/:bbox` - Get archives within map bounds
- `GET /api/archives/timeline` - Stats by decade
- `POST /api/contributions` - Submit new photo (future)

---

## 4. Data Sources for Historical Photos (1900-1990)

### Trusted Cultural & Institutional Sources

#### Primary Sources (Pakistan)
1. **National History & Literary Heritage Division, Pakistan**
   - Official archive of Pakistan historical materials
   - Website: nhld.gov.pk

2. **Karachi Metropolitan Authority (KMC) Archives**
   - Municipal records and urban documentation
   - Contact: Public Records Division

3. **Ismaili Community Archives (Karachi)**
   - Historic Karachi community photographs
   - Well-documented collections

4. **Agha Khan Historic Cities Programme (AKHCP)**
   - Focus on South Asian urban heritage
   - Published research on Karachi

5. **Pakistan Army Signal Corps Historical Records**
   - Military photography from mid-1900s
   - Geographic documentation

#### Secondary Sources (International)
1. **British Library - Asia, Pacific and Africa Collections**
   - Colonial-era Karachi (1900-1947)
   - Crown copyright & public domain materials
   - Website: bl.uk

2. **Library of Congress - South Asian Collections**
   - Diverse historical photographs
   - Open access materials

3. **Internet Archive - Community Collections**
   - Shared historical photo collections
   - User-submitted materials with proper attribution

4. **Google Arts & Culture - South Asia**
   - Partnership materials with museums
   - High-resolution scans

5. **Metropolitan Museum of Art - Open Access Collection**
   - Historical photographs available for use
   - Worldwide geographic coverage

6. **Wikimedia Commons - Historical Photos**
   - Freely licensed photographs with metadata
   - Community-curated collections

7. **Yale University Library - South Asian Collections**
   - Historical archives with geographic metadata

8. **Harvard Library - Open Metadata Initiatives**
   - Digitized collections with permissive licenses

9. **Getty Images - Editorial Historical (Licensing)**
   - Professional historical photography licensing
   - Verifiable attribution & rights

10. **Stanford Digital Repository - South Asia Focus**
    - Academic collections with proper metadata
    - Published research materials

11. **Flickr Commons - Institutional Partner Collections**
    - Partnership with major institutions
    - Historical photo collections with metadata

12. **SOAS Library (School of Oriental & African Studies)**
    - University of London collections
    - South Asian historical materials

#### Digital Repositories
1. **Pakistan Digital Library** (pdl.org.pk)
   - Digitized manuscripts and photographs
   - Open access

2. **South Asian Digital Archive** (sada.osu.edu)
   - Photographs from universities & museums
   - Properly licensed materials

### Data Acquisition Strategy
- Start with 50-100 verified images from 2-3 primary sources
- Build in stages (1900-1930, 1930-1960, 1960-1990)
- Create partnerships with institutions for licensing
- Include metadata: source, photographer, date range, location description
- Focus on landmarks, neighborhoods, infrastructure changes

---

## 4.5 Geotagging Methodology: How Photos Will Be Located

### Three-Tier Geotagging Strategy

#### Tier 1: Embedded EXIF Data (Automated - Highest Accuracy)
- Extract GPS coordinates directly from photo metadata
- Many institutional archives provide georeferenced images
- Automated extraction via Python library: `piexif` or `Pillow`
- **Coverage**: ~20-30% of historical photos (mostly 1960-1990)

#### Tier 2: Institution-Provided Metadata (Manual Curation - High Accuracy)
- Archives often provide location descriptions: "Crawford Market, Karachi, 1925"
- Use **Nominatim** (OpenStreetMap's geocoder) to convert location names to coordinates
- Reverse geocoding to validate addresses
- Create confidence scoring (exact match vs. approximate)
- **Coverage**: ~50-60% of photos with institution metadata

**Example Implementation:**
```python
from geopy.geocoders import Nominatim
geocoder = Nominatim(user_agent="karachi_archives")
location = geocoder.geocode("Crawford Market, Karachi, Pakistan")
# Returns: latitude, longitude with accuracy bounds
```

#### Tier 3: Manual Geo-Research & Community Review (Expert Curation)
- For photos without metadata, use visual landmarks as clues:
  - Recognizable buildings, architecture styles, street patterns
  - Cross-reference with historical maps of Karachi
  - Research historical neighborhood layouts
- Create admin interface for curators to:
  - Manually place pins on map
  - Record confidence level (exact location vs. neighborhood)
  - Add research notes and sources
- Community verification system:
  - Users can suggest corrections
  - Historians/local experts verify placement
  - Rating system for accuracy
- **Coverage**: ~10-20% of more challenging historical photos

### Data Structure for Geotagged Photos

```json
{
  "id": "photo_001",
  "title": "Crawford Market, 1925",
  "image_url": "s3://...",
  "copyright_holder": "British Library",
  "license": "CC-BY-4.0",
  "source_url": "https://...",
  "date_year": 1925,
  "date_decade": "1920-1930",
  "location": {
    "latitude": 24.8406,
    "longitude": 67.0104,
    "accuracy": "exact",
    "location_name": "Crawford Market, Saddar, Karachi",
    "place_type": "landmark"
  },
  "metadata": {
    "photographer": "Unknown",
    "geotag_source": "manual_research",
    "confidence_score": 0.95,
    "research_notes": "Identified by clock tower and market stalls",
    "curator": "username"
  }
}
```

### Tools for Geotagging Process

1. **QGIS** - Geographic Information System for mapping verification
2. **Nominatim/GeoPy** - Address-to-coordinates conversion
3. **GDAL** - Geographic data processing for historical map overlays
4. **Python Scripts** - Batch EXIF extraction and geocoding
5. **Custom Admin Dashboard** - Interface for curators to manually place pins
6. **Historical Maps Integration** - Overlay old Karachi maps on current map

### Accuracy & Validation

- **Exact**: Building-level precision (within ~50m)
- **Neighborhood**: District-level precision (within ~500m)
- **Approximate**: General area (within 1-2km)
- **Display Confidence**: Visual indicators on map (color/opacity based on accuracy)

### Timeline for Geotagging MVP

- 20 sample photos with mixed sources (EXIF + institution metadata)
- Start with well-documented landmarks (1960-1990 with clear references)
- Gradually add manual research tier as community grows

---

## 5. Maps Tool Selection

### Primary Choice: Leaflet.js + OpenStreetMap
**Why:**
- Free, open-source, no API key restrictions
- Lightweight & performant
- Excellent for geo-tagged data
- Large community & plugin ecosystem
- Can add custom map tiles

**Alternatives Considered:**
- **Google Maps** - Requires API key, cost at scale, limited customization
- **Mapbox** - Better styling options but paid after free tier
- **ArcGIS** - Professional but overkill for this use case

### Map Customization
- Add base map layers (street, satellite, historical)
- Custom icons for different photo categories
- Heat map view showing density of archives over time
- Draw neighborhood boundaries

---

## 6. Additional Tools & Technologies

### Frontend Tools
- **TypeScript** - Type safety for large scale projects
- **Vite** - Build tool (fast development, optimized production)
- **Axios** - HTTP client for API calls
- **Date-fns** - Timeline/date manipulation

### Backend Tools
- **SQLAlchemy** - ORM for database management
- **Alembic** - Database migrations
- **PostGIS** - Geographic queries (find archives within radius, boundary queries)
- **Pillow** - Image optimization/thumbnails
- **Python-dotenv** - Environment configuration

### DevOps & Deployment
- **Docker** - Containerization for consistency
- **Docker Compose** - Local development environment
- **GitHub Actions** - CI/CD pipeline
- **Vercel/Railway** - Frontend hosting (free tier available)
- **Render.com or Railway** - Backend hosting

### Data Management
- **DBeaver** - Database visualization & management
- **Postman** - API testing during development
- **GDAL** - Geographic data processing (if working with GeoJSON/shapefiles)

### Analytics & Enhancement (Future)
- **Sentry** - Error tracking
- **Plausible** - Privacy-focused analytics
- **GitHub Issues** - Community contributions & feedback

---

## 7. Project Phases

### Phase 1: MVP (Weeks 1-2)
- Basic Flask backend with 50 sample archives
- Interactive Leaflet map with geotagged photos
- Photo detail modal
- Decade filter
- Static hosting

### Phase 2: Enhanced Discovery (Weeks 3-4)
- Search functionality
- Advanced filters
- Timeline view
- About/sources page
- Better UI/UX polish

### Phase 3: Community & Scale (Weeks 5+)
- User contributions system
- Verification workflow
- Admin dashboard
- API documentation
- Community guidelines

---

## 8. Technology Stack Summary

| Layer | Technology |
|-------|-----------|
| **Frontend** | React/Vue, Tailwind CSS, Leaflet.js, Vite |
| **Backend** | Flask/FastAPI, Python |
| **Database** | PostgreSQL + PostGIS |
| **Maps** | Leaflet.js + OpenStreetMap |
| **Storage** | AWS S3 or local files |
| **Deployment** | Docker, GitHub Actions, Vercel/Railway |
| **Data Sources** | Licensed/open institutional archives |

---

## 9. Success Metrics
- Smooth map interaction with 500+ photos
- Sub-200ms API response times
- Intuitive photo discovery workflow
- 90%+ uptime
- Community engagement (views, shares, contributions)

---

## Next Steps
1. ✅ Finalize this plan with user feedback
2. Set up project repository structure
3. Create database schema & initial data
4. Build backend API endpoints
5. Develop frontend components
6. Integrate map & photo display
7. Test & deploy MVP

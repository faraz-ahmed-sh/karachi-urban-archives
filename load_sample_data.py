"""
Sample Data Loader for Karachi Urban Archives
Loads 20 sample photos with mixed geotagging sources
"""

from app import app, db
from models import Photo, PhotoLocation, AccuracyMetadata
from geotagging import assign_accuracy_to_photo

# Sample photo data with various metadata
SAMPLE_PHOTOS = [
    {
        'title': 'Crawford Market Clock Tower',
        'description': 'Historic Crawford Market in Saddar with its iconic clock tower',
        'image_url': 'https://via.placeholder.com/400x300?text=Crawford+Market+1925',
        'date_year': 1925,
        'date_decade': '1920-1930',
        'copyright_holder': 'British Library',
        'copyright_year': 1925,
        'license': 'CC-BY-4.0',
        'source_url': 'https://www.bl.uk',
        'photographer': 'Unknown Photographer',
        'source_institution': 'British Library - Asia Collections',
        'category': 'landmark',
        'tags': ['market', 'clock_tower', 'saddar', 'historic'],
        'location_description': 'Crawford Market, Saddar, Karachi'
    },
    {
        'title': 'Frere Hall Colonial Building',
        'description': 'Frere Hall during British colonial period',
        'image_url': 'https://via.placeholder.com/400x300?text=Frere+Hall+1950',
        'date_year': 1950,
        'date_decade': '1940-1950',
        'copyright_holder': 'National Archives of Pakistan',
        'copyright_year': 1950,
        'license': 'Public Domain',
        'source_url': 'https://www.na.gov.pk',
        'photographer': 'Government Photographer',
        'source_institution': 'National Archives',
        'category': 'landmark',
        'tags': ['colonial', 'government', 'architecture'],
        'location_description': 'Frere Hall, I.I. Chundrigar Road, Karachi'
    },
    {
        'title': 'Clifton Beach Landscape',
        'description': 'Clifton Beach during the 1960s',
        'image_url': 'https://via.placeholder.com/400x300?text=Clifton+Beach+1965',
        'date_year': 1965,
        'date_decade': '1960-1970',
        'copyright_holder': 'Dawn Newspaper Archives',
        'copyright_year': 1965,
        'license': 'CC-BY-2.0',
        'source_url': 'https://www.dawn.com',
        'photographer': 'Press Photographer',
        'source_institution': 'Dawn Newspaper',
        'category': 'landscape',
        'tags': ['beach', 'clifton', 'coastal'],
        'location_description': 'Clifton Beach, Karachi'
    },
    {
        'title': 'Saddar Bazaar Street Scene',
        'description': 'Busy street market in Saddar',
        'image_url': 'https://via.placeholder.com/400x300?text=Saddar+Bazaar+1975',
        'date_year': 1975,
        'date_decade': '1970-1980',
        'copyright_holder': 'Ismaili Community Archives',
        'copyright_year': 1975,
        'license': 'CC-BY-SA-4.0',
        'source_url': 'https://www.ismaili.org',
        'photographer': 'Community Photographer',
        'source_institution': 'Ismaili Archives',
        'category': 'commercial',
        'tags': ['market', 'bazaar', 'street', 'urban'],
        'location_description': 'Saddar Road, Karachi'
    },
    {
        'title': 'Port Trust Building',
        'description': 'Historic Port Authority building',
        'image_url': 'https://via.placeholder.com/400x300?text=Port+Building+1935',
        'date_year': 1935,
        'date_decade': '1930-1940',
        'copyright_holder': 'Karachi Port Authority',
        'copyright_year': 1935,
        'license': 'Public Domain',
        'source_url': 'https://www.kpt.gov.pk',
        'photographer': 'Port Photographer',
        'source_institution': 'KPT Archives',
        'category': 'infrastructure',
        'tags': ['port', 'building', 'colonial', 'infrastructure'],
        'location_description': 'Karachi Port, Port Trust Road'
    },
    {
        'title': 'Defence Phase II Residential',
        'description': 'Early Defence housing development',
        'image_url': 'https://via.placeholder.com/400x300?text=Defence+1960',
        'date_year': 1960,
        'date_decade': '1960-1970',
        'copyright_holder': 'DHA Records',
        'copyright_year': 1960,
        'license': 'CC-BY-4.0',
        'source_url': 'https://www.dha.com.pk',
        'photographer': 'DHA Photographer',
        'source_institution': 'Defence Housing Authority',
        'category': 'residential',
        'tags': ['housing', 'defence', 'residential'],
        'location_description': 'Defence Housing Authority Phase II'
    },
    {
        'title': 'Empress Market Historic View',
        'description': 'Empress Market in its early years',
        'image_url': 'https://via.placeholder.com/400x300?text=Empress+Market+1920',
        'date_year': 1920,
        'date_decade': '1920-1930',
        'copyright_holder': 'British Library',
        'copyright_year': 1920,
        'license': 'Public Domain',
        'source_url': 'https://www.bl.uk',
        'photographer': 'Colonial Photographer',
        'source_institution': 'British Library',
        'category': 'landmark',
        'tags': ['market', 'empress', 'colonial'],
        'location_description': 'Empress Market, Zaibunnisa Street'
    },
    {
        'title': 'Bagh Ibne Qasim Park',
        'description': 'Historic public garden during British era',
        'image_url': 'https://via.placeholder.com/400x300?text=Bagh+Park+1940',
        'date_year': 1940,
        'date_decade': '1940-1950',
        'copyright_holder': 'National Archives Pakistan',
        'copyright_year': 1940,
        'license': 'Public Domain',
        'source_url': 'https://www.na.gov.pk',
        'photographer': 'Government Photographer',
        'source_institution': 'National Archives',
        'category': 'landmark',
        'tags': ['park', 'garden', 'public_space'],
        'location_description': 'Bagh Ibne Qasim, Karachi'
    },
    {
        'title': 'Malir River Bridge',
        'description': 'Historic bridge over Malir River',
        'image_url': 'https://via.placeholder.com/400x300?text=Malir+Bridge+1945',
        'date_year': 1945,
        'date_decade': '1940-1950',
        'copyright_holder': 'PWD Records',
        'copyright_year': 1945,
        'license': 'Public Domain',
        'source_url': 'https://www.pw.gov.pk',
        'photographer': 'PWD Photographer',
        'source_institution': 'Public Works Department',
        'category': 'infrastructure',
        'tags': ['bridge', 'infrastructure', 'river'],
        'location_description': 'Malir River Bridge, National Highway'
    },
    {
        'title': 'Kharadar Fort Street',
        'description': 'Historic Kharadar fort area',
        'image_url': 'https://via.placeholder.com/400x300?text=Kharadar+1910',
        'date_year': 1910,
        'date_decade': '1900-1910',
        'copyright_holder': 'Library of Congress',
        'copyright_year': 1910,
        'license': 'Public Domain',
        'source_url': 'https://www.loc.gov',
        'photographer': 'British Surveyor',
        'source_institution': 'Library of Congress',
        'category': 'landmark',
        'tags': ['fort', 'historic', 'colonial'],
        'location_description': 'Kharadar Fort, Karachi'
    },
    # More photos without location descriptions (for manual research)
    {
        'title': 'Unknown Street Market 1975',
        'description': 'Bustling street market - location needs research',
        'image_url': 'https://via.placeholder.com/400x300?text=Street+Market',
        'date_year': 1975,
        'date_decade': '1970-1980',
        'copyright_holder': 'Newspaper Archives',
        'copyright_year': 1975,
        'license': 'CC-BY-4.0',
        'source_url': 'https://example.com',
        'photographer': 'Press Photographer',
        'source_institution': 'Local Archive',
        'category': 'commercial',
        'tags': ['market', 'street'],
        'location_description': None  # Needs manual research
    },
    {
        'title': 'Vintage Karachi Street 1965',
        'description': 'Urban street scene - location uncertain',
        'image_url': 'https://via.placeholder.com/400x300?text=Vintage+Street',
        'date_year': 1965,
        'date_decade': '1960-1970',
        'copyright_holder': 'Community Collection',
        'copyright_year': 1965,
        'license': 'CC-BY-SA-4.0',
        'source_url': 'https://example.com',
        'photographer': 'Unknown',
        'source_institution': 'Local Archive',
        'category': 'urban',
        'tags': ['street', 'urban'],
        'location_description': None  # Needs manual research
    },
    {
        'title': 'Colonial Building Detail 1930',
        'description': 'Architectural detail - needs location verification',
        'image_url': 'https://via.placeholder.com/400x300?text=Building+Detail',
        'date_year': 1930,
        'date_decade': '1930-1940',
        'copyright_holder': 'Architectural Records',
        'copyright_year': 1930,
        'license': 'Public Domain',
        'source_url': 'https://example.com',
        'photographer': 'Architect',
        'source_institution': 'Archive',
        'category': 'landmark',
        'tags': ['architecture', 'colonial'],
        'location_description': None  # Needs manual research
    },
]

def load_sample_data():
    """Load sample photos into database"""
    
    with app.app_context():
        # Clear existing data
        db.drop_all()
        db.create_all()
        
        print("Loading sample photo data...")
        
        for i, photo_data in enumerate(SAMPLE_PHOTOS, 1):
            location_desc = photo_data.pop('location_description')
            
            # Create photo
            photo = Photo(**photo_data)
            db.session.add(photo)
            db.session.flush()  # Get the photo ID
            
            # Try automatic geotagging
            from geotagging import geotag_photo_automatic
            result = geotag_photo_automatic(photo.id, location_desc)
            
            # Assign accuracy
            assign_accuracy_to_photo(photo.id)
            
            accuracy = photo.accuracy_metadata
            print(f"  [{i}/{len(SAMPLE_PHOTOS)}] {photo.title}")
            print(f"      Source: {result.get('source')}")
            print(f"      Confidence: {accuracy.confidence_score:.2f} | Level: {accuracy.accuracy_level}")
            
            db.session.commit()
        
        print(f"\n✓ Loaded {len(SAMPLE_PHOTOS)} sample photos")
        
        # Print stats
        total = Photo.query.count()
        geotagged = Photo.query.join(PhotoLocation).count()
        pending = total - geotagged
        
        print(f"\nStats:")
        print(f"  Total photos: {total}")
        print(f"  Geotagged: {geotagged}")
        print(f"  Pending manual curation: {pending}")
        print(f"  Geotagging rate: {geotagged/total*100:.1f}%")

if __name__ == '__main__':
    load_sample_data()
    print("\n✓ Sample data loaded successfully!")
    print("Run: python app.py")
    print("Visit: http://localhost:5000/admin/curation")

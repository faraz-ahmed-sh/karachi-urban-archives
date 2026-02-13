"""
Geotagging utilities for automatic and manual photo location tagging
"""

from PIL import Image
from PIL.Image import Exif
import piexif
from geopy.geocoders import Nominatim
from geopy.exc import GeocoderTimedOut
import logging
from models import db, Photo, PhotoLocation, AccuracyMetadata

logger = logging.getLogger(__name__)
geocoder = Nominatim(user_agent="karachi_urban_archives")


# ============================================================================
# TIER 1: EXIF GPS Extraction
# ============================================================================

def extract_gps_from_exif(image_path):
    """
    Extract GPS coordinates from image EXIF data (Tier 1)
    Returns: dict with latitude, longitude, or None if not found
    """
    try:
        image = Image.open(image_path)
        exif_dict = piexif.load(image.filename)
        
        if 'GPS' in exif_dict:
            gps_ifd = exif_dict['GPS']
            lat = _convert_to_degrees(gps_ifd[piexif.GPSIFD.GPSLatitude])
            lon = _convert_to_degrees(gps_ifd[piexif.GPSIFD.GPSLongitude])
            
            # Check for direction indicators
            if gps_ifd[piexif.GPSIFD.GPSLatitudeRef] == b'S':
                lat = -lat
            if gps_ifd[piexif.GPSIFD.GPSLongitudeRef] == b'W':
                lon = -lon
            
            return {
                'latitude': lat,
                'longitude': lon,
                'accuracy': 0.95,
                'geotag_source': 'exif'
            }
    except Exception as e:
        logger.warning(f"EXIF extraction failed for {image_path}: {str(e)}")
    
    return None


def _convert_to_degrees(value):
    """Convert GPS EXIF format to decimal degrees"""
    d = float(value[0][0]) / float(value[0][1])
    m = float(value[1][0]) / float(value[1][1]) / 60.0
    s = float(value[2][0]) / float(value[2][1]) / 3600.0
    return d + m + s


# ============================================================================
# TIER 2: Geocoding from Institution Metadata
# ============================================================================

def geocode_location_description(location_description):
    """
    Convert location text to coordinates using Nominatim (Tier 2)
    Example: "Crawford Market, Karachi, Pakistan" -> (24.8406, 67.0104)
    Returns: dict with coordinates and confidence, or None
    """
    if not location_description:
        return None
    
    try:
        # Always add Karachi and Pakistan for context
        query = f"{location_description}, Karachi, Pakistan" if "Karachi" not in location_description else location_description
        
        location = geocoder.geocode(query, timeout=10)
        
        if location:
            # Validate it's in Karachi bounds
            karachi_bounds = {
                'min_lat': 24.7,
                'max_lat': 25.0,
                'min_lon': 66.9,
                'max_lon': 67.2
            }
            
            if (karachi_bounds['min_lat'] <= location.latitude <= karachi_bounds['max_lat'] and
                karachi_bounds['min_lon'] <= location.longitude <= karachi_bounds['max_lon']):
                
                return {
                    'latitude': location.latitude,
                    'longitude': location.longitude,
                    'location_name': location.address,
                    'accuracy': 0.80,
                    'geotag_source': 'geocoding'
                }
    except GeocoderTimedOut:
        logger.warning(f"Geocoding timeout for: {location_description}")
    except Exception as e:
        logger.warning(f"Geocoding failed for {location_description}: {str(e)}")
    
    return None


def reverse_geocode_coordinates(latitude, longitude):
    """
    Get location name from coordinates (for validation)
    Returns: location name or None
    """
    try:
        location = geocoder.reverse(f"{latitude}, {longitude}", language='en', timeout=10)
        return location.address
    except Exception as e:
        logger.warning(f"Reverse geocoding failed for {latitude}, {longitude}: {str(e)}")
        return None


# ============================================================================
# Scoring and Accuracy Assignment
# ============================================================================

def assign_accuracy_to_photo(photo_id):
    """
    Assign confidence score and accuracy level to a photo
    Runs automatically after any geotag is added
    """
    photo = Photo.query.get(photo_id)
    if not photo:
        return False
    
    # Get or create accuracy metadata
    accuracy = photo.accuracy_metadata or AccuracyMetadata(photo_id=photo_id)
    
    # Calculate based on available data
    accuracy.calculate_confidence_and_accuracy()
    
    if not photo.accuracy_metadata:
        db.session.add(accuracy)
    
    db.session.commit()
    return True


def geotag_photo_automatic(photo_id, location_description=None, file_path=None):
    """
    Attempt automatic geotagging (Tier 1 + Tier 2)
    Priority: EXIF > Geocoding > Manual
    """
    photo = Photo.query.get(photo_id)
    if not photo:
        return None
    
    # Try EXIF first
    if file_path:
        exif_location = extract_gps_from_exif(file_path)
        if exif_location:
            location = PhotoLocation(
                photo_id=photo_id,
                latitude=exif_location['latitude'],
                longitude=exif_location['longitude'],
                geotag_source='exif',
                location_name=reverse_geocode_coordinates(
                    exif_location['latitude'],
                    exif_location['longitude']
                )
            )
            db.session.add(location)
            db.session.commit()
            assign_accuracy_to_photo(photo_id)
            return {
                'status': 'success',
                'source': 'exif',
                'latitude': exif_location['latitude'],
                'longitude': exif_location['longitude']
            }
    
    # Try geocoding institution metadata
    if location_description:
        geocoded = geocode_location_description(location_description)
        if geocoded:
            location = PhotoLocation(
                photo_id=photo_id,
                latitude=geocoded['latitude'],
                longitude=geocoded['longitude'],
                geotag_source='geocoding',
                location_name=geocoded.get('location_name', location_description)
            )
            db.session.add(location)
            db.session.commit()
            assign_accuracy_to_photo(photo_id)
            return {
                'status': 'success',
                'source': 'geocoding',
                'latitude': geocoded['latitude'],
                'longitude': geocoded['longitude'],
                'confidence': geocoded['accuracy']
            }
    
    # No automatic geotag found
    accuracy = photo.accuracy_metadata or AccuracyMetadata(photo_id=photo_id)
    accuracy.accuracy_level = 'pending'
    accuracy.requires_manual_review = True
    accuracy.confidence_score = 0.0
    
    if not photo.accuracy_metadata:
        db.session.add(accuracy)
    
    db.session.commit()
    
    return {
        'status': 'pending',
        'source': 'manual_review_required'
    }


# ============================================================================
# Manual Curation (Tier 3)
# ============================================================================

def place_manual_pin(photo_id, latitude, longitude, accuracy_level, curator_name, research_notes=None):
    """
    Manually place a pin on the map for a photo (Tier 3)
    accuracy_level: "exact" (50m), "neighborhood" (500m), "approximate" (1-2km)
    """
    photo = Photo.query.get(photo_id)
    if not photo:
        return {'status': 'error', 'message': 'Photo not found'}
    
    # Remove old location if exists
    PhotoLocation.query.filter_by(photo_id=photo_id).delete()
    
    # Create new location
    location_name = reverse_geocode_coordinates(latitude, longitude)
    location = PhotoLocation(
        photo_id=photo_id,
        latitude=latitude,
        longitude=longitude,
        geotag_source='manual',
        location_name=location_name,
        curator_name=curator_name,
        research_notes=research_notes
    )
    
    db.session.add(location)
    
    # Update accuracy
    accuracy = photo.accuracy_metadata or AccuracyMetadata(photo_id=photo_id)
    accuracy.accuracy_level = accuracy_level
    accuracy.manual_research_score = 0.75
    accuracy.calculate_confidence_and_accuracy()
    
    if not photo.accuracy_metadata:
        db.session.add(accuracy)
    
    db.session.commit()
    
    return {
        'status': 'success',
        'photo_id': photo_id,
        'latitude': latitude,
        'longitude': longitude,
        'accuracy_level': accuracy_level,
        'confidence_score': round(accuracy.confidence_score, 2)
    }


def get_pending_photos_for_curation():
    """
    Get all photos that require manual curation
    Sorted by those without any location first
    """
    pending = db.session.query(Photo).join(AccuracyMetadata).filter(
        AccuracyMetadata.requires_manual_review == True
    ).order_by(AccuracyMetadata.created_at).all()
    
    return [p.to_dict() for p in pending]


def get_photo_for_curation(photo_id):
    """Get a single photo with all metadata for curation"""
    photo = Photo.query.get(photo_id)
    if not photo:
        return None
    
    return photo.to_dict()

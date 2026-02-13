"""
Karachi Urban Archives - Flask Backend Application
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
from datetime import datetime
import os

from config import get_config
from models import db, Photo, PhotoLocation, AccuracyMetadata, CuratorSession
from geotagging import (
    geotag_photo_automatic,
    place_manual_pin,
    get_pending_photos_for_curation,
    get_photo_for_curation,
    assign_accuracy_to_photo
)

# Initialize Flask app
app = Flask(__name__)
config = get_config()
app.config.from_object(config)

# Initialize extensions
db.init_app(app)
CORS(app)

# Ensure upload folder exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)


# ============================================================================
# Database and App Context
# ============================================================================

@app.before_request
def init_db():
    """Initialize database on first request"""
    db.create_all()


@app.shell_context_processor
def make_shell_context():
    return {'db': db, 'Photo': Photo}


# ============================================================================
# API Routes - Photo Management
# ============================================================================

@app.route('/api/photos', methods=['GET'])
def get_photos():
    """Get all photos with pagination"""
    page = request.args.get('page', 1, type=int)
    decade = request.args.get('decade', None, type=str)
    
    query = Photo.query
    
    if decade:
        query = query.filter_by(date_decade=decade)
    
    paginated = query.paginate(page=page, per_page=20)
    
    return jsonify({
        'photos': [p.to_dict() for p in paginated.items],
        'total': paginated.total,
        'pages': paginated.pages,
        'current_page': page
    })


@app.route('/api/photos/<int:photo_id>', methods=['GET'])
def get_photo(photo_id):
    """Get single photo with all metadata"""
    photo = Photo.query.get(photo_id)
    
    if not photo:
        return jsonify({'error': 'Photo not found'}), 404
    
    return jsonify(photo.to_dict())


@app.route('/api/photos/search', methods=['GET'])
def search_photos():
    """Search photos by title, description, tags, or location"""
    query_str = request.args.get('q', '', type=str)
    decade = request.args.get('decade', None, type=str)
    category = request.args.get('category', None, type=str)
    
    query = Photo.query
    
    if query_str:
        query = query.filter(
            (Photo.title.ilike(f'%{query_str}%')) |
            (Photo.description.ilike(f'%{query_str}%'))
        )
    
    if decade:
        query = query.filter_by(date_decade=decade)
    
    if category:
        query = query.filter_by(category=category)
    
    photos = query.all()
    
    return jsonify({
        'count': len(photos),
        'photos': [p.to_dict() for p in photos]
    })


@app.route('/api/photos/bounds', methods=['GET'])
def get_photos_in_bounds():
    """Get photos within geographic bounding box"""
    min_lat = request.args.get('min_lat', type=float)
    max_lat = request.args.get('max_lat', type=float)
    min_lon = request.args.get('min_lon', type=float)
    max_lon = request.args.get('max_lon', type=float)
    
    if not all([min_lat, max_lat, min_lon, max_lon]):
        return jsonify({'error': 'Missing bounding box parameters'}), 400
    
    photos = db.session.query(Photo).join(PhotoLocation).filter(
        (PhotoLocation.latitude.between(min_lat, max_lat)) &
        (PhotoLocation.longitude.between(min_lon, max_lon))
    ).all()
    
    return jsonify({
        'count': len(photos),
        'photos': [p.to_dict() for p in photos]
    })


@app.route('/api/photos/timeline', methods=['GET'])
def get_timeline_stats():
    """Get statistics of photos by decade"""
    decades = db.session.query(Photo.date_decade, db.func.count(Photo.id)).group_by(Photo.date_decade).all()
    
    stats = {
        'timeline': [
            {
                'decade': d[0],
                'count': d[1]
            }
            for d in decades
        ],
        'total': sum([d[1] for d in decades])
    }
    
    return jsonify(stats)


# ============================================================================
# API Routes - Admin / Curation
# ============================================================================

@app.route('/api/admin/pending-photos', methods=['GET'])
def get_pending_photos():
    """Get photos pending manual curation"""
    photos = get_pending_photos_for_curation()
    return jsonify({
        'count': len(photos),
        'photos': photos
    })


@app.route('/api/admin/photo/<int:photo_id>/curate', methods=['GET'])
def curate_photo(photo_id):
    """Get photo ready for curation interface"""
    photo = get_photo_for_curation(photo_id)
    
    if not photo:
        return jsonify({'error': 'Photo not found'}), 404
    
    return jsonify(photo)


@app.route('/api/admin/photo/<int:photo_id>/place-pin', methods=['POST'])
def place_pin(photo_id):
    """
    Place manual pin on map for a photo
    Request body:
    {
        "latitude": 24.8406,
        "longitude": 67.0104,
        "accuracy_level": "exact|neighborhood|approximate",
        "curator_name": "John Smith",
        "research_notes": "Identified by clock tower..."
    }
    """
    data = request.json
    
    required_fields = ['latitude', 'longitude', 'accuracy_level', 'curator_name']
    if not all(field in data for field in required_fields):
        return jsonify({
            'error': 'Missing required fields',
            'required': required_fields
        }), 400
    
    if data['accuracy_level'] not in ['exact', 'neighborhood', 'approximate']:
        return jsonify({'error': 'Invalid accuracy_level'}), 400
    
    result = place_manual_pin(
        photo_id=photo_id,
        latitude=data['latitude'],
        longitude=data['longitude'],
        accuracy_level=data['accuracy_level'],
        curator_name=data['curator_name'],
        research_notes=data.get('research_notes', '')
    )
    
    return jsonify(result)


@app.route('/api/admin/photo/<int:photo_id>/accuracy', methods=['GET'])
def get_photo_accuracy(photo_id):
    """Get accuracy metadata for a photo"""
    photo = Photo.query.get(photo_id)
    
    if not photo:
        return jsonify({'error': 'Photo not found'}), 404
    
    accuracy = photo.accuracy_metadata
    
    if not accuracy:
        return jsonify({'error': 'No accuracy metadata found'}), 404
    
    return jsonify(accuracy.to_dict())


@app.route('/api/admin/photo/<int:photo_id>/verify', methods=['POST'])
def verify_photo_location(photo_id):
    """
    Community verification of photo location
    Request body:
    {
        "is_accurate": true|false,
        "verifier_name": "Jane Smith"
    }
    """
    data = request.json
    
    photo = Photo.query.get(photo_id)
    if not photo or not photo.accuracy_metadata:
        return jsonify({'error': 'Photo not found'}), 404
    
    accuracy = photo.accuracy_metadata
    accuracy.community_votes = (accuracy.community_votes or 0) + 1
    
    if data.get('is_accurate', False):
        accuracy.community_accuracy_votes = (accuracy.community_accuracy_votes or 0) + 1
    
    # Recalculate confidence
    accuracy.calculate_confidence_and_accuracy()
    db.session.commit()
    
    return jsonify({
        'status': 'verified',
        'community_votes': accuracy.community_votes,
        'confidence_score': round(accuracy.confidence_score, 2),
        'is_verified': accuracy.is_verified
    })


@app.route('/api/admin/curator-session', methods=['POST'])
def create_curator_session():
    """Start a curation session"""
    data = request.json
    
    session = CuratorSession(
        curator_name=data.get('curator_name', 'Anonymous'),
        curator_email=data.get('curator_email', '')
    )
    
    db.session.add(session)
    db.session.commit()
    
    return jsonify({
        'session_id': session.id,
        'curator_name': session.curator_name,
        'started_at': session.started_at.isoformat()
    })


@app.route('/api/admin/curator-session/<int:session_id>/update', methods=['POST'])
def update_curator_session(session_id):
    """Update curator session statistics"""
    data = request.json
    session = CuratorSession.query.get(session_id)
    
    if not session:
        return jsonify({'error': 'Session not found'}), 404
    
    session.photos_geotagged = data.get('photos_geotagged', session.photos_geotagged)
    session.photos_verified = data.get('photos_verified', session.photos_verified)
    session.last_activity = datetime.utcnow()
    
    db.session.commit()
    
    return jsonify(session.to_dict())


# ============================================================================
# API Routes - Public Archive View
# ============================================================================

@app.route('/api/archives', methods=['GET'])
def get_archives():
    """Get all geotagged archives for map view"""
    photos = Photo.query.join(PhotoLocation).all()
    
    features = []
    for photo in photos:
        location = photo.locations[0] if photo.locations else None
        accuracy = photo.accuracy_metadata
        
        if location:
            feature = {
                'type': 'Feature',
                'geometry': {
                    'type': 'Point',
                    'coordinates': [location.longitude, location.latitude]
                },
                'properties': {
                    'id': photo.id,
                    'title': photo.title,
                    'image_url': photo.image_url,
                    'date_year': photo.date_year,
                    'copyright_holder': photo.copyright_holder,
                    'accuracy_level': accuracy.accuracy_level if accuracy else 'unknown',
                    'confidence_score': round(accuracy.confidence_score, 2) if accuracy else 0
                }
            }
            features.append(feature)
    
    return jsonify({
        'type': 'FeatureCollection',
        'features': features,
        'count': len(features)
    })


@app.route('/api/archives/<int:photo_id>', methods=['GET'])
def get_archive_detail(photo_id):
    """Get full details for archive view (with copyright/license info)"""
    photo = Photo.query.get(photo_id)
    
    if not photo:
        return jsonify({'error': 'Archive not found'}), 404
    
    return jsonify(photo.to_dict())


# ============================================================================
# Health & Status
# ============================================================================

@app.route('/admin/curation', methods=['GET'])
def curation_interface():
    """Admin interface for manual photo curation"""
    from flask import render_template_string
    
    with open('templates/admin_curation.html', 'r') as f:
        html = f.read()
    
    return render_template_string(html)


@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'ok',
        'timestamp': datetime.utcnow().isoformat()
    })


@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Get archive statistics"""
    total_photos = Photo.query.count()
    geotagged_photos = db.session.query(Photo).join(PhotoLocation).count()
    verified_photos = db.session.query(Photo).join(AccuracyMetadata).filter(
        AccuracyMetadata.is_verified == True
    ).count()
    
    return jsonify({
        'total_photos': total_photos,
        'geotagged_photos': geotagged_photos,
        'verified_photos': verified_photos,
        'pending_curation': total_photos - geotagged_photos,
        'geotagging_percentage': round((geotagged_photos / total_photos * 100) if total_photos > 0 else 0, 1)
    })


# ============================================================================
# Error Handlers
# ============================================================================

@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Not found'}), 404


@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error'}), 500


if __name__ == '__main__':
    app.run(debug=True, port=5000)

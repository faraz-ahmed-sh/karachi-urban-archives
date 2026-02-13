from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import json

db = SQLAlchemy()

class Photo(db.Model):
    """Archive photo/video model"""
    __tablename__ = 'photos'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text)
    
    # File information
    image_url = db.Column(db.String(500), nullable=False)
    video_url = db.Column(db.String(500))
    file_path = db.Column(db.String(500))  # Local file path for EXIF extraction
    
    # Date information
    date_year = db.Column(db.Integer)  # e.g., 1925
    date_decade = db.Column(db.String(20))  # e.g., "1920-1930"
    date_range = db.Column(db.String(50))  # e.g., "1920-1930 (approximate)"
    
    # Source/Copyright information
    copyright_holder = db.Column(db.String(255), nullable=False)
    copyright_year = db.Column(db.Integer)
    license = db.Column(db.String(100))  # e.g., "CC-BY-4.0", "Public Domain"
    source_url = db.Column(db.String(500))
    photographer = db.Column(db.String(255))
    source_institution = db.Column(db.String(255))  # e.g., "British Library"
    
    # Metadata
    category = db.Column(db.String(100))  # "landmark", "residential", "commercial", "infrastructure"
    tags = db.Column(db.JSON, default=list)  # ["market", "old_karachi", "saddar"]
    original_metadata = db.Column(db.JSON)  # Original metadata from source
    
    # Relationships
    locations = db.relationship('PhotoLocation', backref='photo', lazy=True, cascade='all, delete-orphan')
    accuracy_metadata = db.relationship('AccuracyMetadata', uselist=False, backref='photo', cascade='all, delete-orphan')
    
    # Tracking
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        location = self.locations[0] if self.locations else None
        accuracy = self.accuracy_metadata
        
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'image_url': self.image_url,
            'video_url': self.video_url,
            'date_year': self.date_year,
            'date_decade': self.date_decade,
            'copyright_holder': self.copyright_holder,
            'copyright_year': self.copyright_year,
            'license': self.license,
            'source_url': self.source_url,
            'photographer': self.photographer,
            'source_institution': self.source_institution,
            'category': self.category,
            'tags': self.tags,
            'location': location.to_dict() if location else None,
            'accuracy': accuracy.to_dict() if accuracy else None,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }


class PhotoLocation(db.Model):
    """Geographic location of a photo"""
    __tablename__ = 'photo_locations'
    
    id = db.Column(db.Integer, primary_key=True)
    photo_id = db.Column(db.Integer, db.ForeignKey('photos.id'), nullable=False)
    
    # Coordinates
    latitude = db.Column(db.Float, nullable=False)
    longitude = db.Column(db.Float, nullable=False)
    
    # Source of geotag
    geotag_source = db.Column(db.String(50), nullable=False)  # "exif", "geocoding", "manual", "community"
    location_name = db.Column(db.String(255))  # e.g., "Crawford Market, Saddar, Karachi"
    place_type = db.Column(db.String(100))  # "landmark", "neighborhood", "street", "building"
    
    # Research notes
    research_notes = db.Column(db.Text)
    
    # Curator information (for manual placements)
    curator_id = db.Column(db.Integer)  # Will link to User model if implemented
    curator_name = db.Column(db.String(255))
    
    # Tracking
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'photo_id': self.photo_id,
            'latitude': self.latitude,
            'longitude': self.longitude,
            'geotag_source': self.geotag_source,
            'location_name': self.location_name,
            'place_type': self.place_type,
            'research_notes': self.research_notes,
            'curator_name': self.curator_name,
            'created_at': self.created_at.isoformat()
        }


class AccuracyMetadata(db.Model):
    """Accuracy scoring and confidence level for each photo"""
    __tablename__ = 'accuracy_metadata'
    
    id = db.Column(db.Integer, primary_key=True)
    photo_id = db.Column(db.Integer, db.ForeignKey('photos.id'), nullable=False, unique=True)
    
    # Confidence score (0.0 to 1.0)
    confidence_score = db.Column(db.Float, default=0.5)  # 0.0-1.0
    
    # Accuracy level: "exact" (50m), "neighborhood" (500m), "approximate" (1-2km), "pending"
    accuracy_level = db.Column(db.String(50), default='pending')
    
    # Visual indicators on map
    accuracy_radius_meters = db.Column(db.Integer)  # Radius in meters for display
    
    # Detailed scoring breakdown
    exif_score = db.Column(db.Float, default=0.0)
    geocoding_score = db.Column(db.Float, default=0.0)
    manual_research_score = db.Column(db.Float, default=0.0)
    community_verification_score = db.Column(db.Float, default=0.0)
    
    # Community voting
    community_votes = db.Column(db.Integer, default=0)
    community_accuracy_votes = db.Column(db.Integer, default=0)  # Votes saying "yes, this is correct"
    
    # Additional metadata
    requires_manual_review = db.Column(db.Boolean, default=False)
    is_verified = db.Column(db.Boolean, default=False)
    verification_notes = db.Column(db.Text)
    
    # Tracking
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'photo_id': self.photo_id,
            'confidence_score': round(self.confidence_score, 2),
            'accuracy_level': self.accuracy_level,
            'accuracy_radius_meters': self.accuracy_radius_meters,
            'requires_manual_review': self.requires_manual_review,
            'is_verified': self.is_verified,
            'verification_notes': self.verification_notes,
            'community_votes': self.community_votes,
            'community_accuracy_votes': self.community_accuracy_votes,
            'created_at': self.created_at.isoformat()
        }
    
    def calculate_confidence_and_accuracy(self):
        """
        Automatically calculate confidence score and accuracy level
        based on geotag source and verification status
        """
        photo = self.photo
        if not photo.locations:
            self.accuracy_level = 'pending'
            self.confidence_score = 0.0
            self.requires_manual_review = True
            return
        
        location = photo.locations[0]
        source = location.geotag_source
        
        # Base scores by source
        if source == 'exif':
            self.confidence_score = 0.95
            self.accuracy_level = 'exact'
            self.accuracy_radius_meters = 50
        elif source == 'geocoding':
            base_score = 0.80
            # Improve with community verification
            if self.community_votes > 0:
                accuracy_ratio = self.community_accuracy_votes / self.community_votes
                self.confidence_score = base_score * (0.5 + accuracy_ratio * 0.5)
            else:
                self.confidence_score = base_score
            self.accuracy_level = 'neighborhood'
            self.accuracy_radius_meters = 500
        elif source == 'manual':
            base_score = 0.75
            # Improve with community verification
            if self.community_votes > 0:
                accuracy_ratio = self.community_accuracy_votes / self.community_votes
                self.confidence_score = base_score * (0.5 + accuracy_ratio * 0.5)
            else:
                self.confidence_score = base_score
            self.accuracy_level = 'neighborhood'
            self.accuracy_radius_meters = 500
        elif source == 'community':
            if self.community_votes > 0:
                accuracy_ratio = self.community_accuracy_votes / self.community_votes
                self.confidence_score = 0.5 + accuracy_ratio * 0.45
            else:
                self.confidence_score = 0.5
            self.accuracy_level = 'approximate'
            self.accuracy_radius_meters = 1000
        else:
            self.accuracy_level = 'pending'
            self.confidence_score = 0.0
            self.requires_manual_review = True
        
        # Verify with minimum votes if manual placement
        if source == 'manual' and self.community_votes >= 3 and self.community_accuracy_votes >= 2:
            self.is_verified = True
        
        self.updated_at = datetime.utcnow()


class CuratorSession(db.Model):
    """Track curator activity for admin dashboard"""
    __tablename__ = 'curator_sessions'
    
    id = db.Column(db.Integer, primary_key=True)
    curator_name = db.Column(db.String(255), nullable=False)
    curator_email = db.Column(db.String(255))
    
    photos_geotagged = db.Column(db.Integer, default=0)
    photos_verified = db.Column(db.Integer, default=0)
    
    started_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_activity = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'curator_name': self.curator_name,
            'photos_geotagged': self.photos_geotagged,
            'photos_verified': self.photos_verified,
            'last_activity': self.last_activity.isoformat()
        }

from datetime import datetime
from typing import Optional, List, Dict, Any
from enum import Enum


class VerificationStatus(str, Enum):
    NEW = "new"
    VERIFIED = "verified"
    IN_PROGRESS = "in_progress"


class AccommodationType(str, Enum):
    GLAMPING = "glamping"
    RESORT = "resort"
    RECREATION_ZONE = "recreation_zone"
    TOURIST_BASE = "tourist_base"
    OTHER = "other"


class RawOrganizationData:
    def __init__(
        self,
        organization_id: str,
        source: str,
        data: Dict[str, Any],
        parsed_at: Optional[datetime] = None
    ):
        self.organization_id = organization_id
        self.source = source
        self.data = data
        self.parsed_at = parsed_at or datetime.utcnow()

    def to_dict(self) -> Dict[str, Any]:
        return {
            "organization_id": self.organization_id,
            "source": self.source,
            "data": self.data,
            "parsed_at": self.parsed_at
        }


class Organization:
    def __init__(
        self,
        organization_id: str,
        sources: List[str],
        city: Optional[str] = None,
        region: Optional[str] = None,
        name: Optional[str] = None,
        coordinates: Optional[Dict[str, float]] = None,
        address: Optional[str] = None,
        accommodation_type: Optional[str] = None,
        contacts: Optional[Dict[str, Any]] = None,
        website: Optional[str] = None,
        social_media: Optional[Dict[str, str]] = None,
        description: Optional[str] = None,
        seo_description: Optional[str] = None,
        whatsapp_template: Optional[str] = None,
        capacity: Optional[Dict[str, int]] = None,
        price_range: Optional[Dict[str, float]] = None,
        photos: Optional[List[str]] = None,
        reviews: Optional[Dict[str, Any]] = None,
        infrastructure: Optional[List[str]] = None,
        amenities: Optional[List[str]] = None,
        verification_status: str = VerificationStatus.NEW,
        category: Optional[str] = None,
        is_fake: Optional[bool] = None,
        lead_score: Optional[float] = None,
        lead_score_details: Optional[Dict[str, Any]] = None,
        created_at: Optional[datetime] = None,
        updated_at: Optional[datetime] = None
    ):
        self.organization_id = organization_id
        self.sources = sources
        self.city = city
        self.region = region
        self.name = name
        self.coordinates = coordinates
        self.address = address
        self.accommodation_type = accommodation_type
        self.contacts = contacts or {}
        self.website = website
        self.social_media = social_media or {}
        self.description = description
        self.seo_description = seo_description
        self.whatsapp_template = whatsapp_template
        self.capacity = capacity
        self.price_range = price_range
        self.photos = photos or []
        self.reviews = reviews
        self.infrastructure = infrastructure or []
        self.amenities = amenities or []
        self.verification_status = verification_status
        self.category = category
        self.is_fake = is_fake
        self.lead_score = lead_score
        self.lead_score_details = lead_score_details or {}
        self.created_at = created_at or datetime.utcnow()
        self.updated_at = updated_at or datetime.utcnow()

    def to_dict(self) -> Dict[str, Any]:
        return {
            "organization_id": self.organization_id,
            "sources": self.sources,
            "city": self.city,
            "region": self.region,
            "name": self.name,
            "coordinates": self.coordinates,
            "address": self.address,
            "accommodation_type": self.accommodation_type,
            "contacts": self.contacts,
            "website": self.website,
            "social_media": self.social_media,
            "description": self.description,
            "seo_description": self.seo_description,
            "whatsapp_template": self.whatsapp_template,
            "capacity": self.capacity,
            "price_range": self.price_range,
            "photos": self.photos,
            "reviews": self.reviews,
            "infrastructure": self.infrastructure,
            "amenities": self.amenities,
            "verification_status": self.verification_status,
            "category": self.category,
            "is_fake": self.is_fake,
            "lead_score": self.lead_score,
            "lead_score_details": self.lead_score_details,
            "created_at": self.created_at,
            "updated_at": self.updated_at
        }

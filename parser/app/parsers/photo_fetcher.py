import requests
import logging
from typing import List, Dict, Any
import os
import time
from parser.app.parsers.real_photo_scraper import RealPhotoScraper

logger = logging.getLogger(__name__)


class PhotoFetcher:
    """Fetch organization photos from Google Custom Search API"""

    def __init__(self):
        # Google Custom Search API
        self.google_api_key = os.getenv("GOOGLE_SEARCH_API_KEY", "")
        self.google_cx = os.getenv("GOOGLE_SEARCH_CX", "")

        # Real photo scraper (Pexels - free, no API key needed)
        self.real_photo_scraper = RealPhotoScraper()

        # Fallback to direct image URLs if no API key
        self.use_api = bool(self.google_api_key and self.google_cx)

        if not self.use_api:
            logger.info("Using real photos from Pexels (no API key required)")

    def fetch_photos(self, organization_name: str, city: str = "", limit: int = 3) -> List[str]:
        """
        Fetch photos for an organization

        Args:
            organization_name: Name of the organization
            city: City name for more specific search
            limit: Maximum number of photos to return (default 3)

        Returns:
            List of photo URLs
        """
        if self.use_api:
            return self._fetch_via_google_api(organization_name, city, limit)
        else:
            # Use real photo scraper (Pexels) - no API key needed
            return self.real_photo_scraper.search_and_get_photos(organization_name, city, limit)

    def _fetch_via_google_api(self, organization_name: str, city: str, limit: int) -> List[str]:
        """Fetch photos using Google Custom Search API"""
        try:
            # Construct search query
            query = f"{organization_name}"
            if city:
                query += f" {city}"
            query += " Kazakhstan hotel resort glamping"

            url = "https://www.googleapis.com/customsearch/v1"
            params = {
                "key": self.google_api_key,
                "cx": self.google_cx,
                "q": query,
                "searchType": "image",
                "num": min(limit, 10),
                "imgSize": "large",
                "safe": "active"
            }

            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()

            photos = []
            if "items" in data:
                for item in data["items"][:limit]:
                    if "link" in item:
                        photos.append(item["link"])

            logger.info(f"Fetched {len(photos)} photos via Google API for {organization_name}")
            return photos

        except Exception as e:
            logger.warning(f"Google API error for {organization_name}: {e}. Using Pexels fallback...")
            # Fallback to Pexels if Google API fails
            return self.real_photo_scraper.search_and_get_photos(organization_name, city, limit)

    def _fetch_via_unsplash(self, organization_name: str, city: str, limit: int) -> List[str]:
        """
        Use Unsplash Source API for real, high-quality photos based on organization type
        This is a free, no-auth-required API that returns actual photos
        """
        try:
            # Determine search query based on organization type
            name_lower = organization_name.lower()

            if "глэмпинг" in name_lower or "glamping" in name_lower:
                keywords = ["glamping", "tent", "camping", "nature"]
            elif "турбаза" in name_lower or "база отдыха" in name_lower:
                keywords = ["mountain", "resort", "cabin", "lake"]
            elif "гостевой дом" in name_lower or "коттедж" in name_lower:
                keywords = ["guesthouse", "cottage", "villa", "house"]
            elif "гостиница" in name_lower or "отель" in name_lower or "hotel" in name_lower:
                keywords = ["hotel", "boutique", "room", "interior"]
            elif "спа" in name_lower or "spa" in name_lower:
                keywords = ["spa", "wellness", "massage", "relax"]
            else:
                keywords = ["hotel", "resort", "accommodation", "travel"]

            photos = []

            # Use Unsplash Source API - no auth required, returns direct image URLs
            # Format: https://source.unsplash.com/1600x900/?keyword1,keyword2
            for i in range(limit):
                # Rotate through keywords to get variety
                keyword = keywords[i % len(keywords)]
                # Add random number to get different photos each time
                seed = int(time.time() * 1000) + i
                photo_url = f"https://source.unsplash.com/1600x900/?{keyword}&sig={seed}"
                photos.append(photo_url)

            logger.info(f"Fetched {len(photos)} real photos via Unsplash Source for {organization_name}")
            return photos

        except Exception as e:
            logger.error(f"Error fetching photos via Unsplash for {organization_name}: {e}")
            return self._get_placeholder_photos(limit)

    def _get_placeholder_photos(self, limit: int) -> List[str]:
        """Get placeholder photos from Lorem Picsum"""
        photos = []
        base_url = "https://picsum.photos/800/600"

        for i in range(limit):
            # Add seed parameter to get consistent but different images
            seed = int(time.time() * 1000) + i
            photos.append(f"{base_url}?random={seed}")

        return photos

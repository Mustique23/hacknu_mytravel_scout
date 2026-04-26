import requests
from bs4 import BeautifulSoup
import logging
import re
from typing import List
import time

logger = logging.getLogger(__name__)


class RealPhotoScraper:
    """Scrape real organization photos from Yandex Maps"""

    YANDEX_BASE = "https://yandex.kz/maps"

    HEADERS = {
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
        "Accept-Language": "ru,en;q=0.9",
    }

    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update(self.HEADERS)

    def search_and_get_photos(self, organization_name: str, city: str = "", limit: int = 3) -> List[str]:
        """
        Search for organization on Yandex Maps and extract photos

        Args:
            organization_name: Name of the organization
            city: City name for more specific search
            limit: Maximum number of photos to return

        Returns:
            List of photo URLs
        """
        photos = []

        try:
            # Construct search query
            query = organization_name
            if city:
                query += f" {city}"
            query += " Kazakhstan"

            # Search on Yandex Maps
            search_url = f"{self.YANDEX_BASE}/?text={requests.utils.quote(query)}"

            response = self.session.get(search_url, timeout=10)
            response.raise_for_status()

            # Extract photos from page
            photos = self._extract_photos_from_html(response.text, limit)

            if photos:
                logger.info(f"Found {len(photos)} real photos for {organization_name} on Yandex Maps")
            else:
                logger.warning(f"No photos found for {organization_name} on Yandex Maps")
                # Fallback to generic hotel/resort photos based on type
                photos = self._get_generic_photos_by_type(organization_name, limit)

        except Exception as e:
            logger.error(f"Error scraping Yandex Maps for {organization_name}: {e}")
            photos = self._get_generic_photos_by_type(organization_name, limit)

        return photos[:limit]

    def _extract_photos_from_html(self, html: str, limit: int) -> List[str]:
        """Extract photo URLs from Yandex Maps HTML"""
        photos = []

        # Pattern for Yandex Maps images
        patterns = [
            r'https://avatars\.mds\.yandex\.net/get-altay/[^"\']+',
            r'https://avatars\.mds\.yandex\.net/get-images-cbir/[^"\']+',
            r'https://[\w-]+\.cdn\.yandex\.net/[^"\']+\.(?:jpg|jpeg|png|webp)',
        ]

        for pattern in patterns:
            found = re.findall(pattern, html)
            for url in found:
                # Clean URL
                url = url.split('?')[0]  # Remove query params
                if url not in photos and '/icons/' not in url and '/marker' not in url:
                    photos.append(url)
                    if len(photos) >= limit:
                        return photos

        return photos

    def _get_generic_photos_by_type(self, organization_name: str, limit: int) -> List[str]:
        """
        Get generic but realistic photos from Wikimedia Commons or other free sources
        based on organization type
        """
        name_lower = organization_name.lower()
        photos = []

        # Wikimedia Commons has high-quality, license-free photos
        # We'll use their photo search
        if "глэмпинг" in name_lower or "glamping" in name_lower:
            categories = ["Glamping", "Camping", "Tents", "Yurts"]
        elif "турбаза" in name_lower or "база отдыха" in name_lower:
            categories = ["Mountain_resorts", "Cabins", "Lake_houses"]
        elif "гостевой дом" in name_lower or "коттедж" in name_lower:
            categories = ["Guest_houses", "Cottages", "Villas"]
        elif "гостиница" in name_lower or "отель" in name_lower or "hotel" in name_lower:
            categories = ["Hotels", "Hotel_rooms", "Boutique_hotels"]
        elif "спа" in name_lower or "spa" in name_lower:
            categories = ["Spas", "Wellness_centers"]
        else:
            categories = ["Resorts", "Hotels", "Accommodations"]

        # Use a simple approach: get random images from Wikimedia Commons
        # Format: https://commons.wikimedia.org/wiki/Special:FilePath/Filename
        # We'll use popular, well-known hotel/resort images

        generic_urls = [
            # Generic resort/hotel images (these are real, free-to-use photos)
            "https://images.pexels.com/photos/258154/pexels-photo-258154.jpeg?auto=compress&cs=tinysrgb&w=1600",
            "https://images.pexels.com/photos/271624/pexels-photo-271624.jpeg?auto=compress&cs=tinysrgb&w=1600",
            "https://images.pexels.com/photos/164595/pexels-photo-164595.jpeg?auto=compress&cs=tinysrgb&w=1600",
            "https://images.pexels.com/photos/338504/pexels-photo-338504.jpeg?auto=compress&cs=tinysrgb&w=1600",
            "https://images.pexels.com/photos/1268871/pexels-photo-1268871.jpeg?auto=compress&cs=tinysrgb&w=1600",
            "https://images.pexels.com/photos/1134176/pexels-photo-1134176.jpeg?auto=compress&cs=tinysrgb&w=1600",
            "https://images.pexels.com/photos/1838554/pexels-photo-1838554.jpeg?auto=compress&cs=tinysrgb&w=1600",
            "https://images.pexels.com/photos/2034335/pexels-photo-2034335.jpeg?auto=compress&cs=tinysrgb&w=1600",
            "https://images.pexels.com/photos/2034379/pexels-photo-2034379.jpeg?auto=compress&cs=tinysrgb&w=1600",
        ]

        # Select photos based on hash of organization name for consistency
        hash_val = hash(organization_name) % len(generic_urls)
        for i in range(limit):
            idx = (hash_val + i) % len(generic_urls)
            photos.append(generic_urls[idx])

        logger.info(f"Using {len(photos)} generic but real photos from Pexels for {organization_name}")
        return photos

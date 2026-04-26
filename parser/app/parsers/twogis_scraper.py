import requests
from bs4 import BeautifulSoup
import logging
import re
from typing import Dict, List, Optional
import time

logger = logging.getLogger(__name__)


class TwoGisScraper:
    """Web scraper for 2GIS to extract photos and contact information"""

    BASE_URL = "https://2gis.kz"

    HEADERS = {
        "accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
        "accept-language": "ru,en;q=0.9,kk;q=0.8",
        "dnt": "1",
        "user-agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 YaBrowser/25.8.0.0 Safari/537.36"
    }

    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update(self.HEADERS)

    def scrape_organization(self, place_id: str, city: str = "astana") -> Dict[str, any]:
        """
        Scrape organization details from 2GIS website

        Args:
            place_id: 2GIS place ID
            city: City slug for URL (default: astana)

        Returns:
            Dict with photos and phones lists
        """
        url = f"{self.BASE_URL}/{city}/firm/{place_id}"

        try:
            response = self.session.get(url, timeout=10)
            response.raise_for_status()

            soup = BeautifulSoup(response.text, 'html.parser')

            photos = self._extract_photos(soup, response.text)
            phones = self._extract_phones(soup, response.text)

            logger.info(f"Scraped place {place_id}: {len(photos)} photos, {len(phones)} phones")

            return {
                "photos": photos,
                "phones": phones
            }

        except Exception as e:
            logger.error(f"Error scraping place {place_id}: {e}")
            return {"photos": [], "phones": []}

    def _extract_photos(self, soup: BeautifulSoup, html: str) -> List[str]:
        """Extract photo URLs from page - organization photos only, not user profiles"""
        photos = []

        # Try to find Open Graph image (usually a good org photo)
        og_image = soup.find("meta", property="og:image")
        if og_image and og_image.get("content"):
            content = og_image["content"]
            # Only add if it's not a user profile photo
            if "/profile/" not in content and "photo_preview_urls" not in content:
                photos.append(content)

        # Try to find images in JSON-LD structured data
        json_ld_scripts = soup.find_all("script", type="application/ld+json")
        for script in json_ld_scripts:
            try:
                import json
                data = json.loads(script.string)
                if isinstance(data, dict) and "image" in data:
                    image = data["image"]
                    if isinstance(image, str):
                        if "/profile/" not in image:
                            photos.append(image)
                    elif isinstance(image, list):
                        for img in image:
                            if isinstance(img, str) and "/profile/" not in img:
                                photos.append(img)
            except:
                pass

        # Try to find organization photo URLs (branch photos, not profile photos)
        # Look for patterns that indicate branch/organization photos
        photo_patterns = [
            r'https://[\w\-\.]+\.2gis\.(?:com|ru|kz)/images/branch/[\w\-/\.]+\.(?:jpg|jpeg|png|webp)',
            r'https://[\w\-\.]+\.2gis\.(?:com|ru|kz)/filiales/photos/[\w\-/\.]+\.(?:jpg|jpeg|png|webp)',
        ]

        for pattern in photo_patterns:
            found_photos = re.findall(pattern, html)
            for photo in found_photos:
                # Exclude user profile photos
                if photo not in photos and "/profile/" not in photo:
                    photos.append(photo)

        # If we still don't have photos, look for any 2gis photos but filter out profiles
        if len(photos) < 3:
            general_pattern = r'https://[\w\-\.]+\.2gis\.(?:com|ru|kz)/images/[\w\-/\.]+\.(?:jpg|jpeg|png|webp)'
            found_photos = re.findall(general_pattern, html)
            for photo in found_photos:
                # Filter out user profile photos, icons, and small images
                if ("/profile/" not in photo and
                    "photo_preview_urls" not in photo and
                    "/icon" not in photo and
                    "64x64" not in photo and
                    photo not in photos):
                    photos.append(photo)
                    if len(photos) >= 5:
                        break

        # Limit to 5 unique photos
        return list(dict.fromkeys(photos))[:5]

    def _extract_phones(self, soup: BeautifulSoup, html: str) -> List[str]:
        """Extract phone numbers from page"""
        phones = []

        # Try to find tel: links
        tel_links = soup.find_all("a", href=re.compile(r'^tel:'))
        for link in tel_links:
            phone = link.get("href", "").replace("tel:", "").strip()
            if phone and phone not in phones:
                phones.append(phone)

        # Try to find phone patterns in data attributes
        phone_elements = soup.find_all(attrs={"data-phone": True})
        for elem in phone_elements:
            phone = elem.get("data-phone", "").strip()
            if phone and phone not in phones:
                phones.append(phone)

        # Only use regex if we didn't find phones via structured data
        # Limit to first 3 phones to avoid capturing unrelated numbers
        if len(phones) < 3:
            # Kazakhstan phone patterns: +7 XXX XXX XX XX, 8 XXX XXX XX XX
            phone_patterns = [
                r'\+7\s?\(?\d{3}\)?\s?\d{3}[-\s]?\d{2}[-\s]?\d{2}',
                r'8\s?\(?\d{3}\)?\s?\d{3}[-\s]?\d{2}[-\s]?\d{2}',
            ]

            for pattern in phone_patterns:
                found_phones = re.findall(pattern, html)
                for phone in found_phones[:3]:  # Limit to first 3 matches
                    # Clean up phone number
                    clean_phone = re.sub(r'[^\d+]', '', phone)
                    if clean_phone.startswith('8'):
                        clean_phone = '+7' + clean_phone[1:]
                    if clean_phone and clean_phone not in phones and len(phones) < 3:
                        phones.append(clean_phone)

        return phones[:3]  # Return max 3 phones

    def get_city_slug(self, city_name: str) -> str:
        """Convert city name to 2GIS URL slug"""
        city_mapping = {
            "Алматы": "almaty",
            "Астана": "astana",
            "Нур-Султан": "astana",
            "Шымкент": "shymkent",
            "Караганда": "karaganda",
            "Актобе": "aktobe",
            "Тараз": "taraz",
            "Павлодар": "pavlodar",
            "Усть-Каменогорск": "ust_kamenogorsk",
            "Семей": "semey",
            "Костанай": "kostanay",
            "Кызылорда": "kyzylorda",
            "Уральск": "uralsk",
            "Атырау": "atyrau",
            "Актау": "aktau",
            "Боровое": "borovoye",
            "Сарыбулак": "astana",  # Borovoye area, use Astana region
        }

        return city_mapping.get(city_name, "astana")

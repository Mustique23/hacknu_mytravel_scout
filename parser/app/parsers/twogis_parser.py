import requests
import hashlib
import logging
import os
from typing import Dict, Any, List, Optional
from shared.models import RawOrganizationData
from shared.database import COLLECTIONS
import time
from parser.app.parsers.twogis_scraper import TwoGisScraper
from parser.app.parsers.photo_fetcher import PhotoFetcher

logger = logging.getLogger(__name__)


class TwoGisParser:
    SOURCE_NAME = "2gis"

    BASE_URL = "https://catalog.api.2gis.com/3.0"
    REVIEWS_URL = "https://public-api.reviews.2gis.com/3.0"

    HEADERS = {
        "accept": "application/json, text/plain, */*",
        "accept-language": "ru,en;q=0.9,kk;q=0.8",
        "dnt": "1",
        "origin": "https://2gis.kz",
        "priority": "u=1, i",
        "referer": "https://2gis.kz/",
        "sec-ch-ua": '"Not)A;Brand";v="8", "Chromium";v="138", "YaBrowser";v="25.8", "Yowser";v="2.5"',
        "sec-ch-ua-mobile": "?0",
        "sec-ch-ua-platform": '"macOS"',
        "sec-fetch-dest": "empty",
        "sec-fetch-mode": "cors",
        "sec-fetch-site": "cross-site",
        "user-agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 YaBrowser/25.8.0.0 Safari/537.36"
    }

    def __init__(self, db, config: Dict[str, Any]):
        self.db = db
        self.collection = db[COLLECTIONS["raw_data"]]
        self.config = config
        self.api_key = os.getenv("TWOGIS_API_KEY")
        self.reviews_api_key = os.getenv("TWOGIS_REVIEWS_API_KEY")
        self.locale = config["locale"]
        self.cities = config["cities"]
        self.keywords = config["keywords"]
        self.reviews_limit = config.get("reviews_limit", 10)
        self.scraper = TwoGisScraper()
        self.photo_fetcher = PhotoFetcher()

    def search_places(self, query: str) -> List[Dict[str, Any]]:
        url = f"{self.BASE_URL}/items"
        params = {
            "key": self.api_key,
            "locale": self.locale,
            "q": query,
            "type": "branch",
            "fields": "items.contact_groups,items.photos"
        }

        try:
            response = requests.get(url, params=params, headers=self.HEADERS, timeout=10)
            response.raise_for_status()
            data = response.json()

            if data.get("meta", {}).get("code") == 200:
                return data.get("result", {}).get("items", [])
            else:
                logger.error(f"API error: {data.get('meta')}")
                return []

        except Exception as e:
            logger.error(f"Error searching places for '{query}': {e}")
            return []

    def get_place_details(self, place_id: str) -> Optional[Dict[str, Any]]:
        url = f"{self.BASE_URL}/items/byid"
        params = {
            "key": self.api_key,
            "id": place_id,
            "fields": "items.reviews,items.contact_groups,items.schedule,items.photos,items.rubrics,items.point"
        }

        try:
            response = requests.get(url, params=params, headers=self.HEADERS, timeout=10)
            response.raise_for_status()
            data = response.json()

            if data.get("meta", {}).get("code") == 200:
                items = data.get("result", {}).get("items", [])
                return items[0] if items else None
            else:
                logger.error(f"API error for place {place_id}: {data.get('meta')}")
                return None

        except Exception as e:
            logger.error(f"Error fetching details for place {place_id}: {e}")
            return None

    def get_reviews(self, place_id: str) -> List[Dict[str, Any]]:
        url = f"{self.REVIEWS_URL}/branches/{place_id}/reviews"
        params = {
            "limit": self.reviews_limit,
            "is_advertiser": "true",
            "fields": "meta.providers,meta.branch_rating,meta.branch_reviews_count,meta.total_count,reviews.hiding_reason,reviews.emojis",
            "without_my_first_review": "false",
            "rated": "true",
            "sort_by": "friends",
            "key": self.reviews_api_key,
            "locale": self.locale
        }

        try:
            response = requests.get(url, params=params, headers=self.HEADERS, timeout=10)
            response.raise_for_status()
            data = response.json()

            return data.get("reviews", [])[:self.reviews_limit]

        except Exception as e:
            logger.error(f"Error fetching reviews for place {place_id}: {e}")
            return []

    def parse_place(self, basic_info: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        place_id = basic_info.get("id")
        if not place_id:
            return None

        logger.info(f"Parsing place: {basic_info.get('name')} (ID: {place_id})")

        details = self.get_place_details(place_id)
        if not details:
            details = basic_info

        time.sleep(0.5)

        reviews = self.get_reviews(place_id)

        time.sleep(0.5)

        # Extract city
        city = self.extract_city(details.get("full_name", ""))

        # Use web scraper to get phones from 2GIS website
        scraped_data = {}
        if city:
            city_slug = self.scraper.get_city_slug(city)
            scraped_data = self.scraper.scrape_organization(place_id, city_slug)
            time.sleep(1)  # Rate limiting for scraping

        # Fetch photos using photo fetcher (Google/Unsplash)
        fetched_photos = []
        if details.get("name") and city:
            fetched_photos = self.photo_fetcher.fetch_photos(
                organization_name=details.get("name"),
                city=city,
                limit=3
            )
            time.sleep(0.5)

        contacts = {}
        if "contact_groups" in details:
            for group in details.get("contact_groups", []):
                for contact in group.get("contacts", []):
                    contact_type = contact.get("type")
                    value = contact.get("value") or contact.get("text")
                    if contact_type and value:
                        if contact_type == "phone":
                            contacts.setdefault("phones", []).append(value)
                        elif contact_type == "website":
                            contacts["website"] = value
                        elif contact_type == "email":
                            contacts["email"] = value

        if not contacts.get("phones") and "contact_groups" in basic_info:
            for group in basic_info.get("contact_groups", []):
                for contact in group.get("contacts", []):
                    contact_type = contact.get("type")
                    value = contact.get("value") or contact.get("text")
                    if contact_type == "phone":
                        contacts.setdefault("phones", []).append(value)

        # Use scraped phones if API didn't provide any
        if not contacts.get("phones") and scraped_data.get("phones"):
            contacts["phones"] = scraped_data["phones"]
            logger.info(f"Using {len(scraped_data['phones'])} scraped phone(s) for {place_id}")

        # Use fetched photos from Google/Unsplash
        photos = fetched_photos
        if photos:
            logger.info(f"Using {len(photos)} fetched photo(s) for {place_id}")

        schedule_info = None
        if "schedule" in details:
            schedule = details.get("schedule", {})
            schedule_info = schedule.get("name") or schedule.get("comment")

        rubrics = []
        if "rubrics" in details:
            for rubric in details.get("rubrics", []):
                if "name" in rubric:
                    rubrics.append(rubric["name"])

        review_data = None
        if "reviews" in details:
            review_data = {
                "rating": details["reviews"].get("general_rating"),
                "count": details["reviews"].get("general_review_count"),
                "items": reviews
            }

        coords = None
        if "point" in details:
            point = details["point"]
            coords = {
                "lat": point.get("lat"),
                "lon": point.get("lon")
            }

        parsed_data = {
            "name": details.get("name"),
            "full_name": details.get("full_name"),
            "address": details.get("address_name"),
            "city": self.extract_city(details.get("full_name", "")),
            "coordinates": coords,
            "accommodation_type": self.extract_type(details.get("purpose_name", ""), rubrics),
            "contacts": contacts,
            "description": details.get("building_name") or details.get("address_comment"),
            "photos": photos,
            "reviews": review_data,
            "schedule": schedule_info,
            "rubrics": rubrics,
            "purpose": details.get("purpose_name")
        }

        return parsed_data

    def extract_city(self, full_name: str) -> Optional[str]:
        if not full_name:
            return None
        parts = full_name.split(",")
        return parts[0].strip() if parts else None

    def extract_type(self, purpose_name: str, rubrics: List[str]) -> Optional[str]:
        purpose_lower = purpose_name.lower() if purpose_name else ""
        rubrics_str = " ".join(rubrics).lower()

        if "глэмпинг" in purpose_lower or "глэмпинг" in rubrics_str:
            return "glamping"
        elif "турбаза" in purpose_lower or "турбаза" in rubrics_str or "база отдыха" in rubrics_str:
            return "tourist_base"
        elif "коттедж" in purpose_lower or "коттедж" in rubrics_str:
            return "resort"
        elif "гостиница" in purpose_lower or "отель" in purpose_lower or "гостиница" in rubrics_str:
            return "resort"
        else:
            return "other"

    def parse(self):
        try:
            logger.info(f"Starting {self.SOURCE_NAME} parser...")

            total_parsed = 0

            for city in self.cities:
                for keyword in self.keywords:
                    query = f"{keyword} {city}"
                    logger.info(f"Searching: {query}")

                    places = self.search_places(query)
                    logger.info(f"Found {len(places)} places for '{query}'")

                    for place in places[:5]:
                        parsed_data = self.parse_place(place)

                        if parsed_data:
                            org_id = place.get("id")

                            raw_data = RawOrganizationData(
                                organization_id=org_id,
                                source=self.SOURCE_NAME,
                                data=parsed_data
                            )

                            self.collection.update_one(
                                {"organization_id": org_id, "source": self.SOURCE_NAME},
                                {"$set": raw_data.to_dict()},
                                upsert=True
                            )

                            total_parsed += 1
                            logger.info(f"Saved: {parsed_data.get('name')} (org_id: {org_id})")

                    time.sleep(1)

            logger.info(f"Successfully parsed {total_parsed} organizations from {self.SOURCE_NAME}")

        except Exception as e:
            logger.error(f"Error in {self.SOURCE_NAME} parser: {e}")

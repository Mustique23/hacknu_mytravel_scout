import logging
from datetime import datetime
from typing import Dict, Any, List
from shared.models import Organization
from shared.database import COLLECTIONS
from enricher.app.ai.claude_enricher import ClaudeEnricher

logger = logging.getLogger(__name__)


class OrganizationEnricher:
    def __init__(self, db):
        self.db = db
        self.raw_collection = db[COLLECTIONS["raw_data"]]
        self.organizations_collection = db[COLLECTIONS["organizations"]]
        self.ai_enricher = ClaudeEnricher()

    def enrich_organization(self, organization_id: str):
        try:
            logger.info(f"Enriching organization: {organization_id}")

            raw_records = list(self.raw_collection.find({"organization_id": organization_id}))

            if not raw_records:
                logger.warning(f"No raw data found for organization: {organization_id}")
                return

            existing_org = self.organizations_collection.find_one({"organization_id": organization_id})

            if existing_org:
                enriched = self._update_organization(existing_org, raw_records)
            else:
                enriched = self._create_organization(organization_id, raw_records)

            self.organizations_collection.update_one(
                {"organization_id": organization_id},
                {"$set": enriched.to_dict()},
                upsert=True
            )

            logger.info(f"Successfully enriched organization: {organization_id}")

        except Exception as e:
            logger.error(f"Error enriching organization {organization_id}: {e}")

    def _create_organization(self, organization_id: str, raw_records: List[Dict[str, Any]]) -> Organization:
        sources = [r["source"] for r in raw_records]

        merged_data = self._merge_raw_data(raw_records)

        seo_description = self.ai_enricher.generate_seo_description(merged_data)
        amenities = self.ai_enricher.extract_amenities(merged_data)
        whatsapp_template = self.ai_enricher.generate_whatsapp_template(merged_data)
        category = self.ai_enricher.categorize_organization(merged_data)
        is_fake = self.ai_enricher.detect_fake_organization(merged_data, raw_records)
        lead_score_result = self.ai_enricher.calculate_lead_score(merged_data)
        lead_score = lead_score_result.get("score")
        lead_score_details = lead_score_result

        org = Organization(
            organization_id=organization_id,
            sources=sources,
            name=merged_data.get("name"),
            city=merged_data.get("city"),
            region=merged_data.get("region"),
            coordinates=merged_data.get("coordinates"),
            address=merged_data.get("address"),
            accommodation_type=merged_data.get("accommodation_type"),
            contacts=merged_data.get("contacts"),
            website=merged_data.get("website"),
            social_media=merged_data.get("social_media"),
            description=merged_data.get("description"),
            seo_description=seo_description,
            whatsapp_template=whatsapp_template,
            capacity=merged_data.get("capacity"),
            price_range=merged_data.get("price_range"),
            photos=merged_data.get("photos"),
            reviews=merged_data.get("reviews"),
            infrastructure=merged_data.get("infrastructure"),
            amenities=amenities,
            category=category,
            is_fake=is_fake,
            lead_score=lead_score,
            lead_score_details=lead_score_details
        )

        return org

    def _update_organization(self, existing: Dict[str, Any], raw_records: List[Dict[str, Any]]) -> Organization:
        sources = list(set(existing.get("sources", []) + [r["source"] for r in raw_records]))

        merged_data = self._merge_raw_data(raw_records)

        # Determine if AI enrichment should be regenerated
        should_regenerate_ai = not existing.get("seo_description") or not existing.get("amenities") or not existing.get("whatsapp_template")

        if should_regenerate_ai:
            seo_description = self.ai_enricher.generate_seo_description(merged_data)
            amenities = self.ai_enricher.extract_amenities(merged_data)
            whatsapp_template = self.ai_enricher.generate_whatsapp_template(merged_data)
        else:
            seo_description = existing.get("seo_description")
            amenities = existing.get("amenities")
            whatsapp_template = existing.get("whatsapp_template")

        # Always regenerate category, fake detection and lead score for updates
        category = self.ai_enricher.categorize_organization(merged_data)
        is_fake = self.ai_enricher.detect_fake_organization(merged_data, raw_records)

        # Calculate new lead score
        lead_score_result = self.ai_enricher.calculate_lead_score(merged_data)
        new_lead_score = lead_score_result.get("score")
        lead_score_details = lead_score_result

        # Check if lead quality significantly decreased
        old_lead_score = existing.get("lead_score", 0)
        if old_lead_score and new_lead_score < old_lead_score - 20:  # Significant drop (>20 points)
            logger.warning(
                f"Lead quality significantly decreased for {merged_data.get('name')}: "
                f"{old_lead_score} -> {new_lead_score}"
            )

        org = Organization(
            organization_id=existing["organization_id"],
            sources=sources,
            name=merged_data.get("name") or existing.get("name"),
            city=merged_data.get("city") or existing.get("city"),
            region=merged_data.get("region") or existing.get("region"),
            coordinates=merged_data.get("coordinates") or existing.get("coordinates"),
            address=merged_data.get("address") or existing.get("address"),
            accommodation_type=merged_data.get("accommodation_type") or existing.get("accommodation_type"),
            contacts=self._merge_dicts(existing.get("contacts", {}), merged_data.get("contacts", {})),
            website=merged_data.get("website") or existing.get("website"),
            social_media=self._merge_dicts(existing.get("social_media", {}), merged_data.get("social_media", {})),
            description=merged_data.get("description") or existing.get("description"),
            seo_description=seo_description,
            whatsapp_template=whatsapp_template,
            capacity=merged_data.get("capacity") or existing.get("capacity"),
            price_range=merged_data.get("price_range") or existing.get("price_range"),
            photos=list(set((existing.get("photos", []) or []) + (merged_data.get("photos", []) or []))),
            reviews=merged_data.get("reviews") or existing.get("reviews"),
            infrastructure=list(set((existing.get("infrastructure", []) or []) + (merged_data.get("infrastructure", []) or []))),
            amenities=amenities,
            verification_status=existing.get("verification_status", "new"),
            category=category,
            is_fake=is_fake,
            lead_score=new_lead_score,
            lead_score_details=lead_score_details,
            created_at=existing.get("created_at"),
            updated_at=datetime.utcnow()
        )

        return org

    def _merge_raw_data(self, raw_records: List[Dict[str, Any]]) -> Dict[str, Any]:
        merged = {}

        for record in raw_records:
            data = record.get("data", {})
            for key, value in data.items():
                if value is not None and (key not in merged or merged[key] is None):
                    merged[key] = value

        return merged

    def _merge_dicts(self, dict1: Dict, dict2: Dict) -> Dict:
        result = dict1.copy()
        for key, value in dict2.items():
            if value is not None:
                result[key] = value
        return result

    def process_all_pending(self):
        logger.info("Processing all pending organizations...")

        pipeline = [
            {"$group": {"_id": "$organization_id"}}
        ]

        org_ids = [doc["_id"] for doc in self.raw_collection.aggregate(pipeline)]

        logger.info(f"Found {len(org_ids)} unique organizations to process")

        for org_id in org_ids:
            self.enrich_organization(org_id)

        logger.info("Finished processing all organizations")

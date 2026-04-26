import os
import anthropic
import random
from typing import Optional, Dict, Any, List
import logging

logger = logging.getLogger(__name__)


class ClaudeEnricher:
    def __init__(self):
        api_key = os.getenv("ANTHROPIC_API_KEY")
        if not api_key or api_key == "your-api-key-here":
            logger.warning("ANTHROPIC_API_KEY not set, AI enrichment will be skipped")
            self.client = None
        else:
            self.client = anthropic.Anthropic(api_key=api_key)

    def generate_seo_description(self, organization_data: Dict[str, Any]) -> Optional[str]:
        if not self.client:
            return None

        name = organization_data.get("name", "объект")
        city = organization_data.get("city", "")
        description = organization_data.get("description", "")
        reviews = organization_data.get("reviews", {})
        rating = reviews.get("rating", 0) if reviews else 0
        review_count = reviews.get("count", 0) if reviews else 0

        review_texts = []
        if reviews and "items" in reviews:
            review_texts = [r.get("text", "") for r in reviews["items"][:5] if r.get("text")]

        prompt = f"""Создай SEO-оптимизированное описание для базы отдыха/глэмпинга на основе следующих данных:

Название: {name}
Город: {city}
Рейтинг: {rating}/5 ({review_count} отзывов)
Исходное описание: {description if description else "отсутствует"}

Последние отзывы посетителей:
{chr(10).join(f"- {text}" for text in review_texts[:3]) if review_texts else "нет отзывов"}

Требования:
- Длина: 150-300 слов
- SEO-оптимизация: естественное упоминание ключевых слов (название, город, тип объекта)
- Структура: краткое вступление, описание удобств/преимуществ, призыв к действию
- Тон: профессиональный, привлекательный, информативный
- Если есть отзывы, упомяни что говорят гости
- Избегай клише и общих фраз
- Пиши на русском языке

Верни только готовый текст описания без заголовков и дополнительных комментариев."""

        try:
            message = self.client.messages.create(
                model="claude-3-5-haiku-20241022",
                max_tokens=500,
                messages=[{
                    "role": "user",
                    "content": prompt
                }]
            )

            description_text = message.content[0].text.strip()
            logger.info(f"Generated SEO description for {name} ({len(description_text)} chars)")
            return description_text

        except Exception as e:
            logger.error(f"Error generating SEO description: {e}")
            return None

    def extract_amenities(self, organization_data: Dict[str, Any]) -> List[str]:
        if not self.client:
            return []

        name = organization_data.get("name", "")
        description = organization_data.get("description", "")
        reviews = organization_data.get("reviews", {})

        review_texts = []
        if reviews and "items" in reviews:
            review_texts = [r.get("text", "") for r in reviews["items"][:10] if r.get("text")]

        prompt = f"""На основе данных об объекте недвижимости определи список удобств и услуг.

Название: {name}
Описание: {description if description else "отсутствует"}

Отзывы:
{chr(10).join(f"- {text}" for text in review_texts[:5]) if review_texts else "нет отзывов"}

Определи какие из следующих удобств присутствуют на объекте:
- Бассейн
- Wi-Fi
- Парковка
- Кондиционер
- Телевизор
- Кухня
- Душ/Ванная
- Мангал/Барбекю
- Сауна/Баня
- Детская площадка
- Спортзал
- Ресторан/Кафе
- Конференц-зал
- Вид на горы/природу
- Отопление
- Камин
- Терраса/Веранда
- Посуда и столовые приборы
- Микроволновая печь
- Духовка
- Холодильник
- Стиральная машина
- Гриль

Верни ТОЛЬКО список удобств через запятую, которые точно или с высокой вероятностью есть на объекте. Без нумерации, без дополнительного текста.
Если нет уверенности - не включай удобство в список.
Пример ответа: Бассейн, Wi-Fi, Парковка, Кухня"""

        try:
            message = self.client.messages.create(
                model="claude-3-5-haiku-20241022",
                max_tokens=200,
                messages=[{
                    "role": "user",
                    "content": prompt
                }]
            )

            amenities_text = message.content[0].text.strip()
            amenities_list = [a.strip() for a in amenities_text.split(",") if a.strip()]
            logger.info(f"Extracted {len(amenities_list)} amenities for {name}")
            return amenities_list

        except Exception as e:
            logger.error(f"Error extracting amenities: {e}")
            return []

    def generate_whatsapp_template(self, organization_data: Dict[str, Any]) -> Optional[str]:
        if not self.client:
            return self._get_default_template(organization_data)

        name = organization_data.get("name", "")
        city = organization_data.get("city", "")
        accommodation_type = organization_data.get("accommodation_type", "")
        reviews = organization_data.get("reviews", {})
        rating = reviews.get("rating", 0) if reviews else 0

        type_mapping = {
            "glamping": "глэмпинг",
            "tourist_base": "база отдыха",
            "resort": "курорт",
            "other": "место отдыха"
        }
        type_ru = type_mapping.get(accommodation_type, "место отдыха")

        social_networks = ["2GIS", "Instagram", "Google Maps"]
        random_social = random.choice(social_networks)

        prompt = f"""Создай персонализированное WhatsApp сообщение для владельца объекта размещения.

Данные об объекте:
- Название: {name}
- Город: {city}
- Тип: {type_ru}
- Рейтинг: {rating}/5

ВАЖНО:
1. Используй формат как в примере ниже
2. Укажи случайную соцсеть: {random_social}
3. Будь персональным - упомяни что-то специфичное об объекте (город, тип, рейтинг)
4. Тон: дружелюбный, лаконичный, ненавязчивый
5. НЕ используй слишком формальные фразы
6. Сохрани структуру с эмодзи ✨

ШАБЛОН:
Привет, [Название]!

Мы заметили ваш потрясающий [тип объекта] рядом с [Локация] в [Соцсеть].
Ваше место явно заслуживает большей аудитории туристов!

mytravel.kz — это топовая платформа путешествий в Казахстане, где вы получите:
✨ 10K+ активных туристов ежемесячно
✨ Лучший рейтинг для премиум объектов
✨ Инструменты управления бронированиями

Хотим добавить вас в каталог. Можно поговорить?

mytravel.kz

Спасибо,
Команда mytravel.kz

Верни только готовый текст сообщения без дополнительных комментариев."""

        try:
            message = self.client.messages.create(
                model="claude-3-5-haiku-20241022",
                max_tokens=400,
                messages=[{
                    "role": "user",
                    "content": prompt
                }]
            )

            template_text = message.content[0].text.strip()
            logger.info(f"Generated WhatsApp template for {name}")
            return template_text

        except Exception as e:
            logger.error(f"Error generating WhatsApp template: {e}")
            return self._get_default_template(organization_data)

    def _get_default_template(self, organization_data: Dict[str, Any]) -> str:
        name = organization_data.get("name", "")
        city = organization_data.get("city", "")
        accommodation_type = organization_data.get("accommodation_type", "место отдыха")

        type_mapping = {
            "glamping": "глэмпинг",
            "tourist_base": "базу отдыха",
            "resort": "курорт",
            "other": "место отдыха"
        }
        type_ru = type_mapping.get(accommodation_type, "место отдыха")

        social_networks = ["2GIS", "Instagram", "Google Maps"]
        random_social = random.choice(social_networks)

        return f"""Привет, {name}!

Мы заметили ваш потрясающий {type_ru} рядом с {city} в {random_social}.
Ваше место явно заслуживает большей аудитории туристов!

mytravel.kz — это топовая платформа путешествий в Казахстане, где вы получите:
✨ 10K+ активных туристов ежемесячно
✨ Лучший рейтинг для премиум объектов
✨ Инструменты управления бронированиями

Хотим добавить вас в каталог. Можно поговорить?

mytravel.kz

Спасибо,
Команда mytravel.kz"""

    def categorize_organization(self, organization_data: Dict[str, Any]) -> Optional[str]:
        """Категоризирует организацию на основе данных"""
        if not self.client:
            return None

        name = organization_data.get("name", "")
        description = organization_data.get("description", "")
        accommodation_type = organization_data.get("accommodation_type", "")
        amenities = organization_data.get("amenities", [])
        infrastructure = organization_data.get("infrastructure", [])
        reviews = organization_data.get("reviews", {})

        review_texts = []
        if reviews and "items" in reviews:
            review_texts = [r.get("text", "") for r in reviews["items"][:5] if r.get("text")]

        prompt = f"""Проанализируй объект размещения и определи его категорию.

Данные об объекте:
Название: {name}
Тип: {accommodation_type}
Описание: {description if description else "отсутствует"}
Удобства: {", ".join(amenities) if amenities else "нет данных"}
Инфраструктура: {", ".join(infrastructure) if infrastructure else "нет данных"}

Отзывы:
{chr(10).join(f"- {text}" for text in review_texts) if review_texts else "нет отзывов"}

Определи ОДНУ наиболее подходящую категорию из списка:
- Премиум глэмпинг (luxury_glamping) - роскошные условия, высокий уровень сервиса, уникальные условия
- Стандартный глэмпинг (standard_glamping) - комфортное размещение в природе, базовые удобства
- База отдыха (recreation_base) - традиционная база отдыха с домиками или комнатами
- Кемпинг (camping) - место для палаток или простые условия размещения
- Санаторий/Курорт (resort) - оздоровительное учреждение, spa-услуги
- Семейный отдых (family_oriented) - ориентирован на семьи с детьми, есть детская инфраструктура
- Спортивный/Активный (sports_oriented) - для любителей активного отдыха, спорта
- Эко-туризм (eco_tourism) - с акцентом на природу и экологичность

Верни ТОЛЬКО одну категорию на английском (например: luxury_glamping или standard_glamping).
Не добавляй объяснений или дополнительного текста."""

        try:
            message = self.client.messages.create(
                model="claude-3-5-haiku-20241022",
                max_tokens=50,
                messages=[{
                    "role": "user",
                    "content": prompt
                }]
            )

            category = message.content[0].text.strip()
            logger.info(f"Categorized {name} as: {category}")
            return category

        except Exception as e:
            logger.error(f"Error categorizing organization: {e}")
            return None

    def detect_fake_organization(self, organization_data: Dict[str, Any], raw_records: List[Dict[str, Any]]) -> bool:
        """
        Определяет является ли организация фейковой.
        Фейк - если организация есть только в Google Maps без других источников.
        """
        sources = [r.get("source", "") for r in raw_records]

        if len(sources) == 1 and "google" in sources[0].lower():
            logger.warning(f"Potential fake detected: {organization_data.get('name')} - only on Google Maps")
            return True

        has_google = any("google" in s.lower() for s in sources)
        has_other = any("google" not in s.lower() for s in sources)

        if has_google and not has_other:
            return True

        return False

    def calculate_lead_score(self, organization_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Рассчитывает привлекательность лида на основе различных факторов.
        Возвращает словарь с общим баллом и детализацией.
        """
        score = 0.0
        details = {}

        contacts = organization_data.get("contacts", {})
        contact_score = 0
        if contacts.get("phone"):
            contact_score += 10
        if contacts.get("email"):
            contact_score += 5
        if contacts.get("whatsapp"):
            contact_score += 5
        details["contacts"] = contact_score
        score += contact_score

        reviews = organization_data.get("reviews", {})
        review_score = 0
        if reviews:
            rating = reviews.get("rating", 0)
            count = reviews.get("count", 0)

            if rating >= 4.5:
                review_score += 15
            elif rating >= 4.0:
                review_score += 12
            elif rating >= 3.5:
                review_score += 8
            elif rating >= 3.0:
                review_score += 5

            if count >= 100:
                review_score += 10
            elif count >= 50:
                review_score += 8
            elif count >= 20:
                review_score += 6
            elif count >= 10:
                review_score += 4
            elif count >= 5:
                review_score += 2

        details["reviews"] = review_score
        score += review_score

        photos = organization_data.get("photos", [])
        photo_score = 0
        if photos:
            photo_count = len(photos)
            if photo_count >= 20:
                photo_score = 15
            elif photo_count >= 10:
                photo_score = 12
            elif photo_count >= 5:
                photo_score = 8
            elif photo_count >= 1:
                photo_score = 5
        details["photos"] = photo_score
        score += photo_score

        online_score = 0
        if organization_data.get("website"):
            online_score += 8
        social_media = organization_data.get("social_media", {})
        if social_media:
            online_score += min(len(social_media) * 2, 7)  # до 7 баллов за соцсети
        details["online_presence"] = online_score
        score += online_score

        amenities = organization_data.get("amenities", [])
        infrastructure = organization_data.get("infrastructure", [])
        facility_score = 0

        total_facilities = len(amenities) + len(infrastructure)
        if total_facilities >= 15:
            facility_score = 15
        elif total_facilities >= 10:
            facility_score = 12
        elif total_facilities >= 5:
            facility_score = 8
        elif total_facilities >= 1:
            facility_score = 5

        details["facilities"] = facility_score
        score += facility_score

        completeness_score = 0
        fields_to_check = ["name", "city", "address", "description", "coordinates"]
        filled_fields = sum(1 for field in fields_to_check if organization_data.get(field))
        completeness_score = (filled_fields / len(fields_to_check)) * 10
        details["completeness"] = round(completeness_score, 2)
        score += completeness_score

        score = round(score, 2)

        if score >= 80:
            quality = "excellent"
        elif score >= 60:
            quality = "good"
        elif score >= 40:
            quality = "medium"
        else:
            quality = "low"

        logger.info(f"Lead score for {organization_data.get('name')}: {score}/100 ({quality})")

        return {
            "score": score,
            "quality": quality,
            "details": details
        }

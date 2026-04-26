# HackNU Project

Система для сбора, обогащения и анализа данных о заведениях (глэмпинги, турбазы, зоны отдыха).

## Архитектура

Проект состоит из независимых модулей:

1. **Parser** - собирает raw данные из различных источников (2GIS)
2. **Enricher** - обогащает и объединяет данные в итоговую модель
3. **Backend** - REST API для доступа к данным
4. **Frontend** - React веб-интерфейс для работы с данными
5. **MongoDB** - хранилище данных

### Поток данных

```
Sources → Parser → raw_organization_data (MongoDB)
                         ↓
                    Enricher → organizations (MongoDB)
                         ↓
                    Backend API → Frontend
```

## Структура проекта

```
hacknu25/
├── shared/              # Общие модели и утилиты
│   ├── models.py        # Модели данных
│   └── database.py      # Конфигурация БД
├── backend/             # FastAPI сервер
│   └── app/
│       ├── main.py      # Точка входа
│       └── routes.py    # API endpoints
├── parser/              # Модуль парсинга
│   └── app/
│       ├── scheduler.py # Cron scheduler (каждые 5 мин)
│       └── parsers/     # Парсеры источников
├── enricher/            # Модуль обогащения
│   └── app/
│       ├── scheduler.py # Cron scheduler (каждые 2 мин)
│       └── enricher.py  # Логика обогащения
├── pyproject.toml       # Общий Poetry для всех модулей
└── docker-compose.yml
```

## Модель данных

### Raw Organization Data (`raw_organization_data`)
Промежуточное хранилище данных от парсеров:
- `organization_id` - уникальный ID организации
- `source` - источник данных
- `data` - сырые данные от парсера
- `parsed_at` - время парсинга

### Organization (`organizations`)
Итоговая обогащенная модель:
- `organization_id` - уникальный ID
- `sources` - список источников
- `name` - название
- `city` / `region` - локация
- `coordinates` - GPS координаты
- `address` - адрес
- `accommodation_type` - тип (glamping, resort, etc.)
- `contacts` - контакты (phone, email)
- `website` / `social_media` - веб-присутствие
- `description` - описание
- `capacity` - количество мест
- `price_range` - ценовой диапазон
- `photos` - фотографии
- `reviews` - отзывы и рейтинги
- `infrastructure` - удобства (WiFi, паркинг, etc.)
- `verification_status` - статус проверки
- `created_at` / `updated_at` - даты

## Запуск

```bash
docker-compose up --build
```

**Доступ к сервисам:**
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

## API Endpoints

### Organizations
- `GET /api/organizations` - список организаций (с фильтрами: city, accommodation_type)
- `GET /api/organizations/{organization_id}` - детали организации

### Raw Data
- `GET /api/raw-data` - сырые данные от парсеров

### Stats
- `GET /api/stats` - статистика (количество записей, источники)

### Docs
- `GET /docs` - Swagger UI документация

## Frontend

React приложение с тремя страницами:

### 1. Список объектов (`/`)
- Карточки организаций с превью фото, названием, городом, рейтингом
- Бейджи уровня лида (горящий/теплый/холодный)
- Кнопка WhatsApp для быстрого контакта
- Поиск по названию и городу
- Фильтры: город, тип размещения, уровень лида

### 2. Детальная карточка (`/organization/:id`)
- Галерея фотографий
- Полная информация об объекте
- Рейтинг компании
- 5 последних отзывов пользователей
- Персонализированный шаблон обращения
- Кнопка связи через WhatsApp

### 3. Статистика (`/stats`)
- Общее количество объектов
- Создано/обновлено за сегодня
- Количество источников данных
- Топ 10 лидов с быстрым доступом
- Кнопки WhatsApp для каждого лида

## Парсер 2GIS

**Конфигурация:** `parser/config.yaml`
- Города: Астана, Алматы
- Ключевые слова: глэмпинги, гостевые дома, турбазы, эко-коттеджи, зоны отдыха
- Сбор отзывов: до 10 на объект

**Собираемые данные:**
- Название, адрес, координаты
- Контакты (телефоны, email, сайт)
- Фотографии (до 5 шт)
- Отзывы с рейтингами
- Рубрики и категории

## Разработка

### Локальный запуск (без Docker)

```bash
poetry install

# Backend
poetry run uvicorn backend.app.main:app --reload

# Parser
poetry run python -m parser.app.scheduler

# Enricher
poetry run python -m enricher.app.scheduler

# Frontend
cd frontend && npm start
```
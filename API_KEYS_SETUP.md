# Как получить API ключи для фотографий

## Google Custom Search API (для реальных фото организаций)

1. Перейдите на https://console.cloud.google.com/
2. Создайте новый проект или выберите существующий
3. Включите "Custom Search API":
   - В меню слева выберите "APIs & Services" → "Library"
   - Найдите "Custom Search API" и нажмите "Enable"
4. Создайте API ключ:
   - "APIs & Services" → "Credentials"
   - "Create Credentials" → "API Key"
   - Скопируйте ключ
5. Создайте Custom Search Engine:
   - Перейдите на https://programmablesearchengine.google.com/
   - "Add" → создайте новый поисковый движок
   - Search the entire web: ВКЛ
   - Image search: ВКЛ
   - Скопируйте Search engine ID (cx)

6. Добавьте в `.env`:
```
GOOGLE_SEARCH_API_KEY=ваш_api_key
GOOGLE_SEARCH_CX=ваш_search_engine_id
```

**Лимиты**: 100 запросов/день бесплатно

---

## Unsplash API (для красивых stock фото)

1. Перейдите на https://unsplash.com/developers
2. Зарегистрируйтесь → "Your apps" → "New Application"
3. Примите Terms → создайте приложение
4. Скопируйте "Access Key"

5. Добавьте в `.env`:
```
UNSPLASH_ACCESS_KEY=ваш_access_key
```

**Лимиты**: 50 запросов/час бесплатно

---

## После получения ключей:

1. Добавьте ключи в файл `.env`
2. Перезапустите parser: `docker-compose restart parser`
3. Очистите старые данные и перепарсите:
```bash
docker exec hacknu_mongo mongosh hacknu --eval "db.raw_organization_data.updateMany({}, {\$set: {'data.photos': []}}); db.organizations.drop();"
docker restart parser
docker restart enricher
```

---

## Текущий статус:

Сейчас система использует **Lorem Picsum** (placeholder фото), потому что API ключи не настроены.
С ключами Google Custom Search вы получите реальные фото организаций из интернета.

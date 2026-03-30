Полноценная учебная система автоматизации закупок:

- **backend** на Django + DRF
- **frontend** как отдельное SPA-приложение на React/Vite
- **PostgreSQL** для данных
- **Redis + Celery** для фоновых задач
- **MailHog** для проверки email-уведомлений

## Контейнеры

- `web` — Django backend API
- `celery` — Celery worker
- `db` — PostgreSQL
- `redis` — Redis broker/result backend
- `mailhog` — локальная почта для разработки
- `frontend` — отдельный frontend-контейнер с production-сборкой React через Nginx

## Адреса после запуска

- Frontend: `http://localhost:3000`
- Backend API root: `http://localhost:8000`
- Swagger: `http://localhost:8000/api/schema/swagger-ui/`
- Django Admin: `http://localhost:8000/admin/`
- MailHog: `http://localhost:8025/`

## Быстрый запуск

```bash
cp .env.example .env
chmod +x scripts/entrypoint.sh
docker compose up -d --build
docker compose exec web python manage.py seed_demo_data
```

## Демо-аккаунты

После `seed_demo_data`:

- `buyer@example.com / Buyer12345`
- `shop@example.com / Shop12345`
- `admin@example.com / Admin12345`

## Что делает frontend

Frontend вынесен в отдельный контейнер и работает как отдельный продукт:

- вход, регистрация, подтверждение email, сброс пароля
- просмотр каталога и карточек товаров
- корзина и подтверждение заказа
- управление контактами пользователя
- просмотр заказов
- кабинет магазина: state, импорт, экспорт, заказы магазина
- кабинет администратора: смена статуса заказов, проверка Celery-задач

## Переменные окружения

Пример уже есть в `.env.example`.

Ключевые переменные:

- `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT`
- `CORS_ALLOWED_ORIGINS`
- `CELERY_BROKER_URL`, `CELERY_RESULT_BACKEND`
- `VITE_API_BASE_URL`

По умолчанию frontend обращается к:

```env
VITE_API_BASE_URL=http://localhost:8000/api/v1
```

## Архитектурные изменения в v3

- встроенный Django template frontend больше не используется как основная UI-точка
- backend теперь работает как отдельный REST API
- frontend собран отдельно в `frontend-app/`
- добавлен `django-cors-headers`
- исправлен `entrypoint.sh`: миграции и `collectstatic` выполняются только у `web`
- docker-compose дополнен сервисом `frontend`

## Импорт каталога

Входите пользователем типа `shop` и используйте frontend раздел **Магазин**.

Доступны варианты:

- импорт YAML-файла
- импорт по `url`
- импорт по `filename`
- импорт из ранее сохранённого `shop.url/shop.filename`

## Экспорт каталога

Для shop-пользователя доступно:

- синхронный экспорт YAML
- асинхронный экспорт через Celery

## Проверка email

Все письма разработки доступны в MailHog:

- `http://localhost:8025/`

Там можно брать:

- токены подтверждения email
- токены сброса пароля
- письма о заказах и смене статусов

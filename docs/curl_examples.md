# curl-примеры для всех endpoint'ов

Переменные окружения:

```bash
export BASE_URL="http://localhost:8000"
export TOKEN_BUYER="<buyer_token>"
export TOKEN_SHOP="<shop_token>"
export TOKEN_ADMIN="<admin_token>"
export PRODUCT_INFO_ID=1
export BASKET_ITEM_ID=1
export BASKET_ID=1
export CONTACT_ID=1
export ORDER_ID=1
export TASK_ID="<celery_task_id>"
```

## 1. Регистрация

```bash
curl -X POST "$BASE_URL/api/v1/auth/register/"       -H "Content-Type: application/json"       -d '{
    "email": "student@example.com",
    "password": "Password123",
    "password2": "Password123",
    "first_name": "Student",
    "last_name": "User",
    "company": "Retail Client",
    "position": "Buyer"
  }'
```

## 2. Подтверждение email

```bash
curl -X POST "$BASE_URL/api/v1/auth/confirm-email/"       -H "Content-Type: application/json"       -d '{
    "email": "student@example.com",
    "token": "PUT-UUID-TOKEN-HERE"
  }'
```

## 3. Вход buyer / shop / admin

```bash
curl -X POST "$BASE_URL/api/v1/auth/login/"       -H "Content-Type: application/json"       -d '{"email": "buyer@example.com", "password": "Buyer12345"}'
```

```bash
curl -X POST "$BASE_URL/api/v1/auth/login/"       -H "Content-Type: application/json"       -d '{"email": "shop@example.com", "password": "Shop12345"}'
```

```bash
curl -X POST "$BASE_URL/api/v1/auth/login/"       -H "Content-Type: application/json"       -d '{"email": "admin@example.com", "password": "Admin12345"}'
```

## 4. Сброс пароля

```bash
curl -X POST "$BASE_URL/api/v1/auth/password-reset/"       -H "Content-Type: application/json"       -d '{"email": "buyer@example.com"}'
```

```bash
curl -X POST "$BASE_URL/api/v1/auth/password-reset/confirm/"       -H "Content-Type: application/json"       -d '{
    "email": "buyer@example.com",
    "token": "PUT-UUID-TOKEN-HERE",
    "new_password": "Buyer12345"
  }'
```

## 5. Профиль

```bash
curl -X GET "$BASE_URL/api/v1/profile/me/"       -H "Authorization: Token $TOKEN_BUYER"
```

## 6. Категории и товары

```bash
curl -X GET "$BASE_URL/api/v1/categories/"
```

```bash
curl -X GET "$BASE_URL/api/v1/products/"
```

```bash
curl -X GET "$BASE_URL/api/v1/products/?search=iphone&category=1&shop=1"
```

```bash
curl -X GET "$BASE_URL/api/v1/products/$PRODUCT_INFO_ID/"
```

## 7. Корзина

```bash
curl -X GET "$BASE_URL/api/v1/basket/"       -H "Authorization: Token $TOKEN_BUYER"
```

```bash
curl -X POST "$BASE_URL/api/v1/basket/"       -H "Authorization: Token $TOKEN_BUYER"       -H "Content-Type: application/json"       -d '{
    "product_info": 1,
    "quantity": 1
  }'
```

```bash
curl -X PATCH "$BASE_URL/api/v1/basket/$BASKET_ITEM_ID/"       -H "Authorization: Token $TOKEN_BUYER"       -H "Content-Type: application/json"       -d '{"quantity": 2}'
```

```bash
curl -X DELETE "$BASE_URL/api/v1/basket/$BASKET_ITEM_ID/"       -H "Authorization: Token $TOKEN_BUYER"
```

## 8. Контакты: телефон и адрес

```bash
curl -X POST "$BASE_URL/api/v1/contacts/"       -H "Authorization: Token $TOKEN_BUYER"       -H "Content-Type: application/json"       -d '{
    "type": "phone",
    "phone": "+79990000000"
  }'
```

```bash
curl -X POST "$BASE_URL/api/v1/contacts/"       -H "Authorization: Token $TOKEN_BUYER"       -H "Content-Type: application/json"       -d '{
    "type": "address",
    "last_name": "Иванов",
    "first_name": "Иван",
    "middle_name": "Иванович",
    "email": "buyer@example.com",
    "phone": "+79990000000",
    "address": "Подъезд 2, этаж 4",
    "city": "Москва",
    "street": "Тверская",
    "house": "1",
    "building": "",
    "structure": "",
    "apartment": "10"
  }'
```

```bash
curl -X GET "$BASE_URL/api/v1/contacts/"       -H "Authorization: Token $TOKEN_BUYER"
```

```bash
curl -X PATCH "$BASE_URL/api/v1/contacts/$CONTACT_ID/"       -H "Authorization: Token $TOKEN_BUYER"       -H "Content-Type: application/json"       -d '{"city": "Санкт-Петербург", "street": "Невский проспект"}'
```

```bash
curl -X DELETE "$BASE_URL/api/v1/contacts/$CONTACT_ID/"       -H "Authorization: Token $TOKEN_BUYER"
```

## 9. Подтверждение заказа

Сначала получите корзину и возьмите `id` корзины.

```bash
curl -X POST "$BASE_URL/api/v1/orders/confirm/"       -H "Authorization: Token $TOKEN_BUYER"       -H "Content-Type: application/json"       -d '{"basket_id": 1, "contact_id": 1}'
```

## 10. История заказов

```bash
curl -X GET "$BASE_URL/api/v1/orders/"       -H "Authorization: Token $TOKEN_BUYER"
```

```bash
curl -X GET "$BASE_URL/api/v1/orders/$ORDER_ID/"       -H "Authorization: Token $TOKEN_BUYER"
```

## 11. Администратор: смена статуса заказа

```bash
curl -X PATCH "$BASE_URL/api/v1/orders/$ORDER_ID/status/"       -H "Authorization: Token $TOKEN_ADMIN"       -H "Content-Type: application/json"       -d '{"state": "assembled"}'
```

## 12. Магазин: состояние магазина

```bash
curl -X GET "$BASE_URL/api/v1/partner/state/"       -H "Authorization: Token $TOKEN_SHOP"
```

```bash
curl -X POST "$BASE_URL/api/v1/partner/state/"       -H "Authorization: Token $TOKEN_SHOP"       -H "Content-Type: application/json"       -d '{
    "name": "Учебный магазин",
    "state": true,
    "filename": "sample_data/shop1.yaml"
  }'
```

## 13. Магазин: импорт каталога

Из файла:

```bash
curl -X POST "$BASE_URL/api/v1/partner/import/"       -H "Authorization: Token $TOKEN_SHOP"       -F "file=@sample_data/shop1.yaml"
```

По url:

```bash
curl -X POST "$BASE_URL/api/v1/partner/import/"       -H "Authorization: Token $TOKEN_SHOP"       -H "Content-Type: application/json"       -d '{"url": "https://example.com/shop1.yaml"}'
```

По filename:

```bash
curl -X POST "$BASE_URL/api/v1/partner/import/"       -H "Authorization: Token $TOKEN_SHOP"       -H "Content-Type: application/json"       -d '{"filename": "sample_data/shop1.yaml"}'
```

По сохранённому `shop.filename` / `shop.url`:

```bash
curl -X POST "$BASE_URL/api/v1/partner/import/"       -H "Authorization: Token $TOKEN_SHOP"       -H "Content-Type: application/json"       -d '{}'
```

## 14. Магазин: экспорт каталога и заказы

```bash
curl -X GET "$BASE_URL/api/v1/partner/export/"       -H "Authorization: Token $TOKEN_SHOP"
```

```bash
curl -X POST "$BASE_URL/api/v1/partner/export-task/"       -H "Authorization: Token $TOKEN_SHOP"       -H "Content-Type: application/json"       -d '{}'
```

```bash
curl -X GET "$BASE_URL/api/v1/partner/orders/"       -H "Authorization: Token $TOKEN_SHOP"
```

## 15. Статус Celery-задачи

```bash
curl -X GET "$BASE_URL/api/v1/tasks/$TASK_ID/"       -H "Authorization: Token $TOKEN_SHOP"
```

## 16. Схема API и документация

```bash
curl -X GET "$BASE_URL/api/schema/"
```

В браузере:

```text
http://localhost:8000/api/schema/swagger-ui/
```

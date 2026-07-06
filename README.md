# Async Payment Processing Service

Это демонстрационный сервис для создания платежей с асинхронной обработкой, публикацией событий через outbox и доставкой уведомлений через webhook.

## Описание

Сервис принимает заявку на платеж, сохраняет её в базу данных, отправляет событие в RabbitMQ через outbox-паттерн и обрабатывает его отдельным consumer. Поддерживаются retry, повторные попытки и DLQ для неуспешных сообщений.

## Стек

- Python 3.14.1
- FastAPI
- SQLAlchemy 2 + asyncpg
- PostgreSQL
- RabbitMQ
- Alembic
- Docker Compose

## Требования

- Docker
- Docker Compose

## Как запустить

1. Клонируйте репозиторий.
2. Перейдите в папку проекта.
3. Создайте локальный файл окружения из шаблона:

```bash
cp .env.example .env
```

4. Запустите сервисы:

```bash
docker compose up -d --build
```

5. Проверьте состояние контейнеров:

```bash
docker compose ps
```

## Где будет доступно приложение

- API: http://localhost:8000
- Swagger UI: http://localhost:8000/docs
- RabbitMQ UI: http://localhost:15672

## Пример запроса

Создание платежа:

```bash
curl -X POST http://localhost:8000/api/v1/payments \
  -H 'Content-Type: application/json' \
  -H 'Idempotency-Key: test-key-001' \
  -H 'x-api-key: secret-key' \
  -d '{
    "amount": 123.45,
    "currency": "USD",
    "description": "Test payment",
    "metadata": {"order_id": 42},
    "webhook_url": "https://example.com/webhook"
  }'
```

## Пример ответа

```json
{
  "id": "...",
  "amount": 123.45,
  "currency": "USD",
  "status": "pending",
  "description": "Test payment"
}
```

## Миграции

Если нужно применить миграции вручную:

```bash
docker compose exec api alembic upgrade head
```


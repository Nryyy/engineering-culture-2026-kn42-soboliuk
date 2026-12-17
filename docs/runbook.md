# Runbook

## Як запустити

```bash
docker run -d --rm --name booking-service -p 127.0.0.1:8000:8000 \
  -e APP_ENV=production ghcr.io/nryyy/engineering-culture-2026-kn42-soboliuk:v0.1.1
```

Очікуваний вивід — ID контейнера.

## Як перевірити, що сервіс живий

```bash
curl -fsS --retry 10 --retry-delay 1 --retry-all-errors http://127.0.0.1:8000/health
```

```json
{"status":"ok","version":"0.1.1"}
```

## Де логи

```bash
docker logs --tail 50 booking-service
```

```text
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8000
```

## Як відкотити реліз

```bash
docker stop booking-service
```

Очікуваний вивід — `booking-service`. Далі виконайте команди з [розділу «Що зробили»](rollback.md#що-зробили).

## Логи та стан сервісу

Для локального запуску JSON-логи йдуть у stdout. Для контейнера з портом
8000 перевірте доступність, лічильники та останні помилки так

```bash
python tools/healthcheck.py http://127.0.0.1:8000
curl -fsS http://127.0.0.1:8000/metrics
docker logs --since 15m booking-service 2>/dev/null | grep '"level": "error"'
```

Код виходу 0 означає HTTP 200 від /health. За іншого коду перевірте
`docker ps -a` і `docker logs --tail 50 booking-service`. Для конкретного
запиту знайдіть значення заголовка X-Request-ID у полі request_id.
Зіставте path, status і duration_ms з [цілями сервісу](slo.md).

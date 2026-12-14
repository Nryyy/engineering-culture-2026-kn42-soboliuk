# Відкат 0.1.1 на 0.1.0

## Що сталось

14 грудня 2026 року о 21:48:03.501 за Києвом запустили [v0.1.1](https://github.com/Nryyy/engineering-culture-2026-kn42-soboliuk/releases/tag/v0.1.1)
тією ж командою, що й попередню версію, змінивши тільки тег.

```bash
docker run --rm -p 8000:8000 ghcr.io/nryyy/engineering-culture-2026-kn42-soboliuk:v0.1.1
```

Docker завантажив образ. Uvicorn запустив процес, але під час ініціалізації
застосунку контейнер завершив роботу з кодом 3.

<details>
<summary>Повний вивід Docker і traceback</summary>

```text
Unable to find image 'ghcr.io/nryyy/engineering-culture-2026-kn42-soboliuk:v0.1.1' locally
v0.1.1: Pulling from nryyy/engineering-culture-2026-kn42-soboliuk
2d72e102964c: Pulling fs layer
6ab8d842e12f: Pulling fs layer
22816b5fb3f1: Pulling fs layer
1d86d317a4e9: Pulling fs layer
8d968724057d: Pulling fs layer
ac93baf8ea6f: Download complete
1d86d317a4e9: Download complete
2d72e102964c: Download complete
22816b5fb3f1: Download complete
8d968724057d: Download complete
22816b5fb3f1: Pull complete
8d968724057d: Pull complete
6ab8d842e12f: Download complete
1d86d317a4e9: Pull complete
6ab8d842e12f: Pull complete
2d72e102964c: Pull complete
Digest: sha256:d5d6b9829a687da3b47b05e8aef39e3619ea66a1a7327106560e88e0bae1d13e
Status: Downloaded newer image for ghcr.io/nryyy/engineering-culture-2026-kn42-soboliuk:v0.1.1
Стартує Starter Service, оточення
INFO:     Started server process [1]
INFO:     Waiting for application startup.
ERROR:    Traceback (most recent call last):
  File "/usr/local/lib/python3.12/site-packages/starlette/routing.py", line 661, in lifespan
    async with self.lifespan_context(app) as maybe_state:
               ^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.12/contextlib.py", line 210, in __aenter__
    return await anext(self.gen)
           ^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.12/site-packages/fastapi/routing.py", line 265, in merged_lifespan
    async with nested_context(app) as maybe_nested_state:
               ^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.12/contextlib.py", line 210, in __aenter__
    return await anext(self.gen)
           ^^^^^^^^^^^^^^^^^^^^^
  File "/app/src/app/config.py", line 42, in lifespan
    raise RuntimeError(
RuntimeError: Змінна оточення APP_ENV не задана. Сервіс не стартує без неї: задайте APP_ENV в оточенні контейнера, наприклад APP_ENV=local.

ERROR:    Application startup failed. Exiting.
```

</details>

## Як зрозуміли

Через 8,75 с від запуску у виводі з’явився рядок

```text
RuntimeError: Змінна оточення APP_ENV не задана. Сервіс не стартує без неї: задайте APP_ENV в оточенні контейнера, наприклад APP_ENV=local.
```

З версії 0.1.1 перевірка в `lifespan` вимагає непорожню `APP_ENV`.
Локальний файл `.env` не потрапляє в образ, а команда змінну не передала.

## Що зробили

Запустили вже завантажену [v0.1.0](https://github.com/Nryyy/engineering-culture-2026-kn42-soboliuk/releases/tag/v0.1.0).
Ця версія використовує `local` за замовчуванням.

```bash
id=$(docker run -d --rm -p 8000:8000 ghcr.io/nryyy/engineering-culture-2026-kn42-soboliuk:v0.1.0)
curl -fsS --retry 12 --retry-delay 1 --retry-all-errors http://127.0.0.1:8000/health
```

Після двох порожніх відповідей під час старту о 21:48:15.418 отримали

```json
{"status":"ok","version":"0.1.0"}
```

Відкат зайняв **0,198 хв** (11,89 с за секундоміром PowerShell). Відлік почався
безпосередньо перед першим `docker run` і завершився після успішного запиту.
Він включає завантаження 0.1.1. Образ 0.1.0 вже був у локальному кеші.
Відновили доступність API. Бронювання зберігаються в пам’яті й не переносяться
між контейнерами.

## Що далі

Після перевірки зупиніть контейнер 0.1.0 і дочекайтесь звільнення порту 8000.
У Docker Desktop перша спроба одразу після зупинки повернула помилку прив’язки порту.
Повторний запуск того самого образу 0.1.1 з явним оточенням пройшов успішно.

```bash
docker stop "$id"
docker run -d --rm -p 127.0.0.1:8000:8000 -e APP_ENV=production ghcr.io/nryyy/engineering-culture-2026-kn42-soboliuk:v0.1.1
curl -fsS --retry 10 --retry-delay 1 --retry-all-errors http://127.0.0.1:8000/health
```

```json
{"status":"ok","version":"0.1.1"}
```

У README залишили перевірену команду для 0.1.0, яку можна виконати без
додаткових змінних. Для запуску 0.1.1 виберіть оточення явно.

## Що зробили б інакше

Усі 54 тести пройшли, бо вони не запускали сервер із конфігурацією контейнера.
Перед публікацією варто піднімати образ з оточенням для розгортання і перевіряти
версію через `/health`. Окремо варто перевіряти зрозуміле повідомлення про помилку
за відсутності `APP_ENV`.

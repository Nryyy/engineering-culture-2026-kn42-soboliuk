FROM python:3.12-slim

WORKDIR /app

# Python бачить пакет у src, а порт доступний через мережу контейнера.
# Решту налаштувань передаємо під час запуску без копіювання .env.
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app/src \
    APP_HOST=0.0.0.0

# Зміни в src не скидають кеш встановлених залежностей.
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# Сервіс читає код і зберігає бронювання в пам’яті, тому йому досить прав app.
RUN useradd --create-home --uid 1000 app
COPY src/ ./src/
USER app

# Точка входу та сама, що в make run. Типовий порт можна змінити через APP_PORT.
EXPOSE 8000
CMD ["python", "-m", "app"]

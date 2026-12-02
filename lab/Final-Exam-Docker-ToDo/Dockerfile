# ---------------------------------------------------------------
# Task Tracker (Django To-Do) - Docker image
# ---------------------------------------------------------------

# 1. Base image: official slim Python image (small, Debian based)
FROM python:3.13-slim

# Python settings: no .pyc files, print logs straight away
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# 2. Working directory inside the container
WORKDIR /app

# 3. Copy only the dependency list first, so Docker can cache this layer
COPY requirements.txt .

# 4. Install the dependencies (Django, Gunicorn, WhiteNoise)
RUN pip install --no-cache-dir -r requirements.txt

# 5. Copy the application source code
COPY . .

# Collect CSS / JS / images into /app/staticfiles (served by WhiteNoise)
RUN python manage.py collectstatic --noinput

# 6. Application settings: port, data folder, production mode
ENV PORT=3000 \
    DATA_DIR=/app/data \
    DJANGO_DEBUG=False

# The SQLite database lives here; mount ./docker-data on this path
RUN mkdir -p /app/data
VOLUME ["/app/data"]

# 7. Document the port the app listens on
EXPOSE 3000

# 8. Start: create/update the database tables, then run Gunicorn on 0.0.0.0
CMD ["sh", "-c", "python manage.py migrate --noinput && exec gunicorn todo_project.wsgi:application --bind 0.0.0.0:${PORT} --workers 2 --access-logfile -"]

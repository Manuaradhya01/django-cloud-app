# Django Cloud App

Production Django + PostgreSQL + Docker stack deployed on AWS EC2 (`16.112.237.107`).

## Live Environment

- **Live URL:** `http://16.112.237.107`
- **Reverse Proxy:** Host Nginx listens on port `80` and forwards traffic to `127.0.0.1:8000`.
- **Production App Directory:** `/home/ubuntu/app`

## Teammate Quickstart

1. Clone the repository:
   ```bash
   git clone https://github.com/Manuaradhya01/django-cloud-app.git
   cd django-cloud-app
   ```
2. Create a local `.env` file (never commit `.env` to Git) containing:
   ```env
   DEBUG=True
   SECRET_KEY=local-dev-secret-key
   ALLOWED_HOSTS=localhost,127.0.0.1
   POSTGRES_DB=app_db
   POSTGRES_USER=app_user
   POSTGRES_PASSWORD=local-dev-password
   DB_HOST=db
   DB_PORT=5432
   ```
3. Add your Django application files (`Dockerfile`, `requirements.txt`, `manage.py`, and the `config` project package) and test locally with:
   ```bash
   docker compose up --build
   ```
4. Push to `main` (or merge a PR into `main`) to trigger automatic CI/CD deployment to `http://16.112.237.107`.

## Backend Rules

1. **Django Project Package:** Name the Django project package `config` so `gunicorn config.wsgi:application --bind 0.0.0.0:8000` works out of the box.
2. **Environment Variables:** Read `SECRET_KEY`, `DEBUG`, `ALLOWED_HOSTS`, `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `DB_HOST`, and `DB_PORT` from environment variables. Never commit `.env`.
3. **Required Python Packages (`requirements.txt`):** Include `gunicorn`, `psycopg2-binary`, and `whitenoise`.
4. **Dockerfile:** Expose port `8000` (`EXPOSE 8000`).

## DevOps & CI/CD Rules

1. **Database Service Name:** Keep the PostgreSQL service named `db` in `docker-compose.yml` (`/home/ubuntu/backups/backup_db.sh` runs `pg_dump` against the `db` container daily at 2:00 AM).
2. **Web Port Binding:** Keep `web` bound to `127.0.0.1:8000:8000` so external HTTP traffic routes through host Nginx on port `80`.
3. **Auto-Deploy Workflow:** `.github/workflows/deploy.yml` runs on every push to `main` using `EC2_HOST`, `EC2_USER`, and `EC2_SSH_KEY` repository secrets to pull `origin main`, run `docker compose up -d --build`, prune old images, and verify `http://127.0.0.1:8000` responds cleanly.

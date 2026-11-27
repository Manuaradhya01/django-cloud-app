# Django Cloud App

Production repository for the 3-member Django + PostgreSQL + Docker application deployed on EC2.

## Live Environment

- **Live URL:** `http://16.112.237.107`
- **Reverse Proxy:** Host Nginx listens on port `80` and proxies traffic to `127.0.0.1:8000`.
- **Production App Directory:** `/home/ubuntu/app`

## Backend Rules

1. **Django Project Package:** Name the Django project configuration package `config` so `gunicorn config.wsgi:application --bind 0.0.0.0:8000` resolves cleanly.
2. **Environment Variables:** Read all runtime configuration from environment variables (never commit `.env` to Git):
   - `SECRET_KEY`
   - `DEBUG`
   - `ALLOWED_HOSTS`
   - `POSTGRES_DB`
   - `POSTGRES_USER`
   - `POSTGRES_PASSWORD`
   - `DB_HOST`
   - `DB_PORT`
3. **Dependencies (`requirements.txt`):** Include `gunicorn`, `psycopg2-binary`, and `whitenoise`.
4. **Container Port (`Dockerfile`):** Expose port `8000` (`EXPOSE 8000`).

## DevOps & CI/CD Rules

1. **Database Service Name:** Keep the PostgreSQL service named `db` in `docker-compose.yml`; daily backups in `/home/ubuntu/backups/backup_db.sh` target the `db` container.
2. **Web Port Binding:** Keep the `web` service bound to `127.0.0.1:8000:8000` so external traffic flows strictly through host Nginx on port `80`.
3. **GitHub Repository Secrets:** Add the following secrets under **Settings → Secrets and variables → Actions**:
   - `EC2_HOST`: `16.112.237.107`
   - `EC2_USER`: `ubuntu`
   - `EC2_SSH_KEY`: Private SSH key authorized for `ubuntu` on this server.
4. **Auto-Deploy:** Pushing to `main` triggers `.github/workflows/deploy.yml`, which connects to EC2 via SSH, pulls `origin main`, rebuilds and restarts containers with `docker compose up -d --build`, and prunes dangling images.

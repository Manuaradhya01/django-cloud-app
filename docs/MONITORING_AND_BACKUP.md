# Container Monitoring, Logging, and Backup & Recovery

Production observability, log management, and PostgreSQL disaster recovery guide for `django-cloud-app` on EC2 (`16.112.237.107`).

---

## 1. Container Healthchecks

The production stack in [`docker-compose.yml`](../docker-compose.yml) enforces dependency readiness using Docker healthchecks:

- **PostgreSQL (`db` / `app-db-1`):**
  ```yaml
  healthcheck:
    test: ["CMD-SHELL", "pg_isready -U $${POSTGRES_USER:-app_user} -d $${POSTGRES_DB:-app_db}"]
    interval: 10s
    timeout: 5s
    retries: 5
    start_period: 10s
  ```
- **Django / Gunicorn (`web` / `app-web-1`):** Configured with `depends_on: db: condition: service_healthy` so migrations and Gunicorn only start once PostgreSQL accepts connections.

### Verification Commands
```bash
cd /home/ubuntu/app
docker compose ps
docker inspect --format '{{.Name}} | Status={{.State.Status}} | Health={{.State.Health.Status}} | FailingStreak={{.State.Health.FailingStreak}}' app-db-1
```

---

## 2. Resource & Performance Tracking

Monitor live container CPU/memory/network/disk I/O alongside host memory and storage utilization:

```bash
# Container CPU, memory, network, and block I/O snapshot
docker stats --no-stream

# Host RAM & swap utilization
free -h

# Host disk & filesystem usage
df -h

# Docker image, container, volume, and build cache disk usage
docker system df
```

**Observed Production Baseline:**
- `app-web-1`: ~37.2 MiB RAM (`~4.1%` of 908.6 MiB), `< 0.1%` idle CPU
- `app-db-1`: ~21.7 MiB RAM (`~2.4%` of 908.6 MiB), `0.00%` idle CPU
- Host root filesystem (`/`): `19G` total (`~38%` used, `12G` available)

To reclaim dangling images or unused build cache manually:
```bash
docker image prune -f
docker builder prune -f
```

---

## 3. Centralized Log Management

Docker daemon-level log rotation is configured in `/etc/docker/daemon.json` to prevent container logs from exhausting host disk space:

```json
{
  "log-driver": "json-file",
  "log-opts": {
    "max-size": "10m",
    "max-file": "3"
  }
}
```

### Viewing Logs
```bash
cd /home/ubuntu/app

# Recent Gunicorn / Django application logs
docker compose logs --tail=50 web

# Live stream across all services
docker compose logs -f --tail=100

# Host Nginx reverse-proxy logs
sudo tail -n 50 /var/log/nginx/access.log /var/log/nginx/error.log
```

---

## 4. Automated PostgreSQL Backups (`pg_dump` + Cron)

### Backup Script (`/home/ubuntu/backups/backup_db.sh`)
Daily backups run via `/home/ubuntu/backups/backup_db.sh`:
1. Loads database credentials (`POSTGRES_DB`, `POSTGRES_USER`) from `/home/ubuntu/app/.env`.
2. Runs `docker compose exec -T db pg_dump -U "$DB_USER" "$DB_NAME"` inside `/home/ubuntu/app`.
3. Compresses the dump with `gzip` into `/home/ubuntu/backups/<db_name>_<YYYYMMDD_HHMMSS>.sql.gz`.
4. Deletes `.sql*` archives older than 7 days (`find /home/ubuntu/backups -type f -name "*.sql*" -mtime +7 -delete`).

### Cron Schedule
Scheduled under the `ubuntu` user (`crontab -l`) to run daily at **2:00 AM UTC**:
```cron
0 2 * * * /home/ubuntu/backups/backup_db.sh >> /home/ubuntu/backups/backup.log 2>&1
```

### Manual Backup & Integrity Verification
```bash
/home/ubuntu/backups/backup_db.sh
ls -lh /home/ubuntu/backups/
gzip -tv /home/ubuntu/backups/app_db_*.sql.gz
```

---

## 5. Disaster Recovery & Database Restore Procedure

Follow these steps to restore PostgreSQL from a `.sql.gz` backup archive:

1. **Verify the backup archive integrity before restoring:**
   ```bash
   BACKUP_FILE="/home/ubuntu/backups/app_db_YYYYMMDD_HHMMSS.sql.gz"
   gzip -tv "$BACKUP_FILE"
   ```

2. **Stop the `web` container to prevent active writes during restore:**
   ```bash
   cd /home/ubuntu/app
   docker compose stop web
   ```

3. **Ensure `db` is running and healthy, then restore the SQL dump:**
   ```bash
   docker compose up -d db
   set -a && source /home/ubuntu/app/.env && set +a
   gunzip -c "$BACKUP_FILE" | docker compose exec -T db psql -U "$POSTGRES_USER" -d "$POSTGRES_DB"
   ```
   *(If restoring onto a clean database or overwriting existing tables cleanly, drop and recreate the schema or database first with `DROP SCHEMA public CASCADE; CREATE SCHEMA public;`.)*

4. **Restart `web`, verify migrations, and confirm health:**
   ```bash
   docker compose start web
   docker compose ps
   curl -I http://127.0.0.1:8000
   ```

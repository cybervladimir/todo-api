# todo-api

Small Flask + PostgreSQL API for DevOps practice.



## Architecture

### Docker Compose

```mermaid
flowchart LR
  client[Browser / curl]

  subgraph host["Host"]
    port["127.0.0.1:8080"]
  end

  subgraph compose["Docker Compose project"]
    subgraph frontend["network: frontend"]
      web["web<br/>nginx-unprivileged :8080<br/>(frontend + backend)"]
    end

    subgraph backend["network: backend (internal)"]
      api["api<br/>gunicorn + Flask :8000"]
      db[("db<br/>PostgreSQL :5432")]
    end

    vol[("volume: pg_data")]
  end

  client --> port --> web
  web -->|"/api/ proxy_pass"| api
  api -->|DATABASE_URL| db
  db --- vol
```
### Start order

```mermaid
flowchart LR
  db["1. db<br/>healthcheck: pg_isready"] -->|service_healthy| api["2. api<br/>healthcheck: GET /ready"]
  api -->|service_healthy| web["3. web<br/>healthcheck: wget :8080/"]
```

## Run tests locally
```bash
docker run -d --name todo-db -p 5432:5432 \
  -e POSTGRES_USER=todo -e POSTGRES_PASSWORD=todo -e POSTGRES_DB=todo \
  postgres:19-alpine
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt pytest
export DATABASE_URL=postgresql://todo:todo@localhost:5432/todo
pytest
```
The password above is for a throwaway local database only.

## Clone repo

```bash
git clone https://github.com/cybervladimir/todo-api.git
cd todo-api
```

## Docker-compose quick start
Pulls images from Docker Hub without building locally:
```bash
cp .env.example .env
docker compose -f docker-compose.prod.yml up -d
```
Build locally
```bash
cp .env.example .env
docker compose up -d --build 
```

## CI/CD

GitHub Actions workflow (`.github/workflows/ci.yml`):

| Event | Jobs |
| :--- | :--- |
| **Pull Request** | `gitleaks`, `lint` (ruff), `test` (pytest + Postgres), `docker-check` (hadolint + compose smoke test), `trivy` (fs scan) |
| **Push to `main`** | All checks above → build images → Trivy image scan → push to Docker Hub (`sha` tag) → test docker-compose.prod with actual images |
| **Tag `v*`** | All checks above → build, scan & push (`semver` + `latest` tags) → GitHub Release |

### Releases

```bash
git tag v1.0.0
git push origin v1.0.0
```

Pre-release tags (e.g. `v1.0.0-rc1`) are published as GitHub Pre-releases and do not update the `latest` Docker tag.


## Endpoints
- GET    /health          liveness, no database check
- GET    /ready           readiness, checks the database
- GET    /todos
- POST   /todos           {"title": "something"}
- PATCH  /todos/<id>      {"done": true}
- DELETE /todos/<id>

## Environment variables
- DATABASE_URL  (required) e.g. postgresql://user:password@host:5432/dbname
- LOG_LEVEL     (default INFO)
- PORT          (dev server only, default 8000)

## Known issues
 - database url will break if password contains special letters

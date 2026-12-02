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
    docker run -d --name todo-db -p 5432:5432 \
      -e POSTGRES_USER=todo -e POSTGRES_PASSWORD=todo -e POSTGRES_DB=todo \
      postgres:16
    python -m venv .venv && source .venv/bin/activate
    pip install -r requirements.txt pytest
    export DATABASE_URL=postgresql://todo:todo@localhost:5432/todo
    pytest

The password above is for a throwaway local database only.

## Run the app (production server)
    gunicorn --bind 0.0.0.0:8000 --workers 2 --access-logfile - app:app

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
 - database url will brake if password contains special letters

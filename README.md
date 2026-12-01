# todo-api

Small Flask + PostgreSQL API for DevOps practice.

## Architecture

```mermaid
flowchart LR
  df[Dockerfile] --> build[docker build]
  src["app.py, requirements.txt<br/>(filtered by .dockerignore)"] --> build
  build --> img([todo-api image])
  img -->|docker run| container

  subgraph container["Container (runs as appuser)"]
    gunicorn["gunicorn :8000"] --> flask["Flask app"]
    hc[HEALTHCHECK] -->|"GET /health"| flask
  end

style container fill:#1e1e1e,stroke:#555,stroke-width:2px,color:#e0e0e0

  client[Client] -->|HTTP| gunicorn
  flask -->|DATABASE_URL| db[(PostgreSQL)]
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

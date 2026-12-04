import logging
import os

import psycopg
from flask import Flask, jsonify, request
from psycopg.rows import dict_row

logging.basicConfig(level=os.environ.get("LOG_LEVEL", "INFO"))
logger = logging.getLogger(__name__)

DATABASE_URL = os.environ.get("DATABASE_URL")
if not DATABASE_URL:
    raise RuntimeError("DATABASE_URL environment variable is required")

MAX_TITLE_LENGTH = 200


def get_conn():
    # "with get_conn() as conn" commits on success, rolls back on error, then closes
    return psycopg.connect(DATABASE_URL, row_factory=dict_row, connect_timeout=3)


def init_db():
    with get_conn() as conn:
        # Advisory lock: several gunicorn workers can start at the same time
        conn.execute("SELECT pg_advisory_xact_lock(42)")
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS todos (
                id         SERIAL PRIMARY KEY,
                title      TEXT NOT NULL,
                done       BOOLEAN NOT NULL DEFAULT FALSE,
                created_at TIMESTAMPTZ NOT NULL DEFAULT now()
            )
            """
        )


app = Flask(__name__)
init_db()


@app.get("/health")
def health():
    # Liveness: the process is alive. Does not touch the database.
    return jsonify(status="ok")


@app.get("/ready")
def ready():
    # Readiness: the app can serve traffic, so the database must answer.
    try:
        with get_conn() as conn:
            conn.execute("SELECT 1")
    except psycopg.Error:
        logger.exception("Database is not ready")
        return jsonify(status="unavailable"), 503
    return jsonify(status="ok")


@app.get("/todos")
def list_todos():
    with get_conn() as conn:
        rows = conn.execute("SELECT id, title, done FROM todos ORDER BY id").fetchall()
    return jsonify(rows)


@app.post("/todos")
def add_todo():
    data = request.get_json(silent=True) or {}
    title = str(data.get("title", "")).strip()
    if not title:
        return jsonify(error="title is required"), 400
    if len(title) > MAX_TITLE_LENGTH:
        return jsonify(
            error=f"title must be at most {MAX_TITLE_LENGTH} characters"
        ), 400

    with get_conn() as conn:
        row = conn.execute(
            "INSERT INTO todos (title) VALUES (%s) RETURNING id, title, done",
            (title,),
        ).fetchone()
    logger.info("Created todo id=%s", row["id"])
    return jsonify(row), 201


@app.patch("/todos/<int:todo_id>")
def update_todo(todo_id):
    data = request.get_json(silent=True) or {}
    if not isinstance(data.get("done"), bool):
        return jsonify(error="done must be true or false"), 400

    with get_conn() as conn:
        row = conn.execute(
            "UPDATE todos SET done = %s WHERE id = %s RETURNING id, title, done",
            (data["done"], todo_id),
        ).fetchone()
    if row is None:
        return jsonify(error="not found"), 404
    return jsonify(row)


@app.delete("/todos/<int:todo_id>")
def delete_todo(todo_id):
    with get_conn() as conn:
        cur = conn.execute("DELETE FROM todos WHERE id = %s", (todo_id,))
    if cur.rowcount == 0:
        return jsonify(error="not found"), 404
    return "", 204


if __name__ == "__main__":
    # Dev server only. In production use gunicorn (see README).
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "8000")))

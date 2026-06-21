"""Tiny SQLite persistence layer for local-first ReelForge runs."""

from __future__ import annotations

from contextlib import contextmanager
from datetime import datetime, timezone
import json
from pathlib import Path
import sqlite3
from typing import Any, Iterator

from app.config import get_settings
from app.models import GenerateRequest, JobRead, StoryboardShot


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _db_path() -> Path:
    path = Path(get_settings().database_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


@contextmanager
def connect() -> Iterator[sqlite3.Connection]:
    conn = sqlite3.connect(_db_path())
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db() -> None:
    with connect() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS jobs (
                id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                idea TEXT NOT NULL,
                script TEXT,
                style TEXT NOT NULL,
                audience TEXT NOT NULL,
                aspect_ratio TEXT NOT NULL,
                duration_seconds INTEGER NOT NULL,
                shot_count INTEGER NOT NULL,
                provider TEXT NOT NULL,
                status TEXT NOT NULL,
                progress INTEGER NOT NULL,
                error TEXT,
                output_path TEXT,
                shots_json TEXT NOT NULL,
                logs_json TEXT NOT NULL,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
            """
        )


def create_job(job_id: str, request: GenerateRequest) -> JobRead:
    now = utc_now()
    with connect() as conn:
        conn.execute(
            """
            INSERT INTO jobs (
                id, title, idea, script, style, audience, aspect_ratio,
                duration_seconds, shot_count, provider, status, progress,
                error, output_path, shots_json, logs_json, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                job_id,
                request.title,
                request.idea,
                request.script,
                request.style,
                request.audience,
                request.aspect_ratio,
                request.duration_seconds,
                request.shot_count,
                request.provider,
                "queued",
                0,
                None,
                None,
                "[]",
                json.dumps(["Job queued"], ensure_ascii=False),
                now,
                now,
            ),
        )
    return get_job(job_id)


def update_job(job_id: str, **fields: Any) -> None:
    if not fields:
        return
    fields["updated_at"] = utc_now()
    keys = list(fields.keys())
    values = [fields[key] for key in keys]
    assignments = ", ".join(f"{key} = ?" for key in keys)
    with connect() as conn:
        conn.execute(f"UPDATE jobs SET {assignments} WHERE id = ?", (*values, job_id))


def append_log(job_id: str, message: str) -> None:
    job = get_job(job_id)
    logs = [*job.logs, message]
    update_job(job_id, logs_json=json.dumps(logs[-80:], ensure_ascii=False))


def set_storyboard(job_id: str, shots: list[StoryboardShot]) -> None:
    update_job(
        job_id,
        shots_json=json.dumps([shot.model_dump() for shot in shots], ensure_ascii=False),
    )


def _row_to_job(row: sqlite3.Row) -> JobRead:
    output_path = row["output_path"]
    output_url = f"/media/{Path(output_path).name}" if output_path else None
    download_url = f"/api/jobs/{row['id']}/download" if output_path else None
    shot_data = json.loads(row["shots_json"] or "[]")
    return JobRead(
        id=row["id"],
        title=row["title"],
        idea=row["idea"],
        script=row["script"],
        style=row["style"],
        audience=row["audience"],
        aspect_ratio=row["aspect_ratio"],
        duration_seconds=row["duration_seconds"],
        shot_count=row["shot_count"],
        provider=row["provider"],
        status=row["status"],
        progress=row["progress"],
        error=row["error"],
        output_url=output_url,
        download_url=download_url,
        shots=[StoryboardShot(**item) for item in shot_data],
        logs=json.loads(row["logs_json"] or "[]"),
        created_at=datetime.fromisoformat(row["created_at"]),
        updated_at=datetime.fromisoformat(row["updated_at"]),
    )


def get_job(job_id: str) -> JobRead:
    with connect() as conn:
        row = conn.execute("SELECT * FROM jobs WHERE id = ?", (job_id,)).fetchone()
    if row is None:
        raise KeyError(job_id)
    return _row_to_job(row)


def list_jobs(limit: int = 20) -> list[JobRead]:
    with connect() as conn:
        rows = conn.execute(
            "SELECT * FROM jobs ORDER BY created_at DESC LIMIT ?",
            (limit,),
        ).fetchall()
    return [_row_to_job(row) for row in rows]


def delete_job(job_id: str) -> None:
    with connect() as conn:
        conn.execute("DELETE FROM jobs WHERE id = ?", (job_id,))


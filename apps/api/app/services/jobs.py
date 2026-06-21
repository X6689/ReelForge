"""Job orchestration for storyboard and video rendering."""

from __future__ import annotations

from pathlib import Path
import threading
import uuid

from app.config import get_settings
from app.models import GenerateRequest, StoryboardPreviewRequest
from app.providers import get_video_provider
from app.services.storyboard import build_storyboard
from app import storage


_semaphore: threading.Semaphore | None = None


def _job_semaphore() -> threading.Semaphore:
    global _semaphore
    if _semaphore is None:
        _semaphore = threading.Semaphore(get_settings().max_concurrent_jobs)
    return _semaphore


def create_job(request: GenerateRequest) -> str:
    job_id = uuid.uuid4().hex
    storage.create_job(job_id, request)
    return job_id


def run_job(job_id: str) -> None:
    with _job_semaphore():
        settings = get_settings()
        job = storage.get_job(job_id)
        request = GenerateRequest(
            title=job.title,
            idea=job.idea,
            script=job.script,
            style=job.style,
            audience=job.audience,
            aspect_ratio=job.aspect_ratio,
            duration_seconds=job.duration_seconds,
            shot_count=job.shot_count,
            provider=job.provider,
        )
        try:
            storage.update_job(job_id, status="storyboarding", progress=12, error=None)
            storage.append_log(job_id, "Building storyboard")
            shots = build_storyboard(
                StoryboardPreviewRequest(
                    title=request.title,
                    idea=request.idea,
                    script=request.script,
                    style=request.style,
                    audience=request.audience,
                    aspect_ratio=request.aspect_ratio,
                    duration_seconds=request.duration_seconds,
                    shot_count=request.shot_count,
                )
            )
            storage.set_storyboard(job_id, shots)

            storage.update_job(job_id, status="rendering", progress=45)
            storage.append_log(job_id, f"Rendering with provider: {request.provider}")
            provider = get_video_provider(request.provider, settings)
            output_dir = Path(settings.storage_dir)
            output_dir.mkdir(parents=True, exist_ok=True)
            final_path = provider.render(job_id, request, shots, output_dir)

            storage.update_job(
                job_id,
                status="completed",
                progress=100,
                output_path=str(final_path),
                error=None,
            )
            storage.append_log(job_id, "Video completed")
        except Exception as exc:  # noqa: BLE001 - surfaced to the user as job failure.
            storage.update_job(job_id, status="failed", progress=100, error=str(exc))
            storage.append_log(job_id, f"Failed: {exc}")


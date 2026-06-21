"""FastAPI entrypoint for ReelForge."""

from pathlib import Path

from fastapi import BackgroundTasks, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app import storage
from app.config import get_settings
from app.models import ConfigRead, GenerateRequest, JobRead, ProviderRead, StoryboardPreviewRequest, StoryboardShot
from app.providers import list_providers
from app.services.jobs import create_job, run_job
from app.services.storyboard import build_storyboard


settings = get_settings()
Path(settings.storage_dir).mkdir(parents=True, exist_ok=True)
Path(settings.database_path).parent.mkdir(parents=True, exist_ok=True)
storage.init_db()

app = FastAPI(title=settings.app_name, version=settings.app_version)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/media", StaticFiles(directory=settings.storage_dir), name="media")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/config", response_model=ConfigRead)
def config() -> ConfigRead:
    providers = [ProviderRead(**item) for item in list_providers(settings)]
    return ConfigRead(
        app_name=settings.app_name,
        app_version=settings.app_version,
        active_provider=settings.video_provider,
        providers=providers,
    )


@app.post("/api/storyboard/preview", response_model=list[StoryboardShot])
def storyboard_preview(request: StoryboardPreviewRequest) -> list[StoryboardShot]:
    return build_storyboard(request)


@app.post("/api/jobs", response_model=JobRead, status_code=202)
def submit_job(request: GenerateRequest, background_tasks: BackgroundTasks) -> JobRead:
    request.provider = request.provider or settings.video_provider
    job_id = create_job(request)
    background_tasks.add_task(run_job, job_id)
    return storage.get_job(job_id)


@app.get("/api/jobs", response_model=list[JobRead])
def jobs(limit: int = 20) -> list[JobRead]:
    return storage.list_jobs(limit=min(limit, 100))


@app.get("/api/jobs/{job_id}", response_model=JobRead)
def job(job_id: str) -> JobRead:
    try:
        return storage.get_job(job_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="Job not found") from exc


@app.post("/api/jobs/{job_id}/retry", response_model=JobRead, status_code=202)
def retry_job(job_id: str, background_tasks: BackgroundTasks) -> JobRead:
    try:
        current = storage.get_job(job_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="Job not found") from exc
    storage.update_job(
        job_id,
        status="queued",
        progress=0,
        error=None,
        output_path=None,
        logs_json='["Retry queued"]',
    )
    background_tasks.add_task(run_job, current.id)
    return storage.get_job(job_id)


@app.delete("/api/jobs/{job_id}", status_code=204)
def delete_job(job_id: str) -> None:
    try:
        current = storage.get_job(job_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="Job not found") from exc
    if current.output_url:
        media_name = current.output_url.rsplit("/", 1)[-1]
        media_path = Path(settings.storage_dir) / media_name
        media_path.unlink(missing_ok=True)
    storage.delete_job(job_id)


@app.get("/api/jobs/{job_id}/download")
def download_job(job_id: str) -> FileResponse:
    try:
        current = storage.get_job(job_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="Job not found") from exc
    if not current.output_url:
        raise HTTPException(status_code=409, detail="Video is not ready")
    media_name = current.output_url.rsplit("/", 1)[-1]
    media_path = Path(settings.storage_dir) / media_name
    if not media_path.exists():
        raise HTTPException(status_code=404, detail="Video file is missing")
    return FileResponse(
        media_path,
        media_type="video/mp4",
        filename=f"{current.title.replace(' ', '-')}-{job_id[:8]}.mp4",
    )


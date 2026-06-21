"""Runtime configuration loaded from environment variables."""

from functools import lru_cache
import os
from typing import Literal


ProviderMode = Literal["per-shot", "single"]


class Settings:
    app_name: str = "ReelForge API"
    app_version: str = "0.1.0"

    def __init__(self) -> None:
        self.environment = os.getenv("APP_ENV", "development")
        self.video_provider = os.getenv("VIDEO_PROVIDER", "demo").lower()
        self.ffmpeg_path = os.getenv("FFMPEG_PATH", "ffmpeg")
        self.storage_dir = os.getenv("STORAGE_DIR", "./storage")
        self.database_path = os.getenv("DATABASE_PATH", "./data/reelforge.db")
        self.max_concurrent_jobs = int(os.getenv("MAX_CONCURRENT_JOBS", "1"))
        self.cors_origins = [
            item.strip()
            for item in os.getenv(
                "CORS_ORIGINS",
                "http://localhost:3000,http://127.0.0.1:3000,http://localhost:5173",
            ).split(",")
            if item.strip()
        ]
        self.video_api_key = os.getenv("VIDEO_API_KEY", "")
        self.video_api_base_url = os.getenv("VIDEO_API_BASE_URL", "")
        self.video_model = os.getenv("VIDEO_MODEL", "")
        self.video_api_submit_url = os.getenv("VIDEO_API_SUBMIT_URL", "")
        self.video_api_status_url = os.getenv("VIDEO_API_STATUS_URL", "")
        self.video_api_status_method = os.getenv("VIDEO_API_STATUS_METHOD", "GET").upper()
        self.video_api_auth_header = os.getenv("VIDEO_API_AUTH_HEADER", "Authorization")
        self.video_api_auth_scheme = os.getenv("VIDEO_API_AUTH_SCHEME", "Bearer")
        self.video_api_extra_headers = os.getenv("VIDEO_API_EXTRA_HEADERS_JSON", "{}")
        self.video_api_extra_payload = os.getenv("VIDEO_API_EXTRA_PAYLOAD_JSON", "{}")
        self.video_api_prompt_field = os.getenv("VIDEO_API_PROMPT_FIELD", "prompt")
        self.video_api_model_field = os.getenv("VIDEO_API_MODEL_FIELD", "model")
        self.video_api_task_id_path = os.getenv("VIDEO_API_TASK_ID_PATH", "id,data.id,task_id,data.task_id")
        self.video_api_status_path = os.getenv("VIDEO_API_STATUS_PATH", "status,data.status")
        self.video_api_video_url_path = os.getenv(
            "VIDEO_API_VIDEO_URL_PATH",
            "video_url,data.video_url,output.video_url,data.output.video_url",
        )
        self.video_api_error_path = os.getenv("VIDEO_API_ERROR_PATH", "error,message,data.error,data.message")
        self.video_api_success_values = {
            item.strip().lower()
            for item in os.getenv("VIDEO_API_SUCCESS_VALUES", "succeeded,success,completed,done").split(",")
            if item.strip()
        }
        self.video_api_failure_values = {
            item.strip().lower()
            for item in os.getenv("VIDEO_API_FAILURE_VALUES", "failed,error,canceled,cancelled").split(",")
            if item.strip()
        }
        self.video_api_timeout_seconds = int(os.getenv("VIDEO_API_TIMEOUT_SECONDS", "60"))
        self.video_api_poll_interval_seconds = float(os.getenv("VIDEO_API_POLL_INTERVAL_SECONDS", "5"))
        self.video_api_max_poll_seconds = int(os.getenv("VIDEO_API_MAX_POLL_SECONDS", "900"))
        self.video_api_mode: ProviderMode = (
            "single" if os.getenv("VIDEO_API_MODE", "per-shot").lower() == "single" else "per-shot"
        )


@lru_cache
def get_settings() -> Settings:
    return Settings()

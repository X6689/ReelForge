"""Provider registry for video generation backends."""

from app.config import Settings
from app.providers.base import VideoProvider
from app.providers.demo import DemoVideoProvider
from app.providers.generic_http import GenericHttpVideoProvider


def get_video_provider(provider_id: str, settings: Settings) -> VideoProvider:
    if provider_id == "generic-http":
        return GenericHttpVideoProvider(settings)
    return DemoVideoProvider(settings)


def list_providers(settings: Settings) -> list[dict[str, object]]:
    return [
        {
            "id": "demo",
            "name": "Demo FFmpeg renderer",
            "configured": True,
            "description": "No API key required. Generates synthetic MP4 clips locally.",
        },
        {
            "id": "generic-http",
            "name": "Generic async video API",
            "configured": bool(settings.video_api_key and settings.video_api_base_url),
            "description": "Template adapter for real text-to-video providers.",
        },
    ]


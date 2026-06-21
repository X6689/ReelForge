"""Provider interface."""

from pathlib import Path
from typing import Protocol

from app.models import GenerateRequest, StoryboardShot


class VideoProvider(Protocol):
    id: str

    def render(
        self,
        job_id: str,
        request: GenerateRequest,
        shots: list[StoryboardShot],
        output_dir: Path,
    ) -> Path:
        """Render storyboard shots and return the final MP4 path."""


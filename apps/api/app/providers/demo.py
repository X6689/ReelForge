"""Local demo provider that renders simple MP4 clips with FFmpeg."""

from __future__ import annotations

from pathlib import Path
import shlex
import subprocess
import textwrap

from app.config import Settings
from app.models import GenerateRequest, StoryboardShot


PALETTE = [
    "0x12355B",
    "0x0E7490",
    "0x7C2D12",
    "0x365314",
    "0x4C1D95",
    "0x991B1B",
    "0x374151",
    "0x0F766E",
]


class DemoVideoProvider:
    id = "demo"

    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    def render(
        self,
        job_id: str,
        request: GenerateRequest,
        shots: list[StoryboardShot],
        output_dir: Path,
    ) -> Path:
        job_dir = output_dir / job_id
        job_dir.mkdir(parents=True, exist_ok=True)
        clips: list[Path] = []
        size = "720x1280" if request.aspect_ratio == "9:16" else "1280x720"
        if request.aspect_ratio == "1:1":
            size = "1080x1080"

        for shot in shots:
            clip_path = job_dir / f"shot-{shot.index:02d}.mp4"
            self._render_clip(clip_path, shot, request, size)
            clips.append(clip_path)

        list_file = job_dir / "concat.txt"
        list_file.write_text(
            "\n".join(f"file {shlex.quote(str(path.as_posix()))}" for path in clips),
            encoding="utf-8",
        )

        final_path = output_dir / f"{job_id}.mp4"
        subprocess.run(
            [
                self.settings.ffmpeg_path,
                "-y",
                "-loglevel",
                "error",
                "-f",
                "concat",
                "-safe",
                "0",
                "-i",
                str(list_file),
                "-c",
                "copy",
                str(final_path),
            ],
            check=True,
        )
        return final_path

    def _render_clip(
        self,
        clip_path: Path,
        shot: StoryboardShot,
        request: GenerateRequest,
        size: str,
    ) -> None:
        color = PALETTE[(shot.index - 1) % len(PALETTE)]
        font_file = Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
        font_option = f"fontfile={font_file}:" if font_file.exists() else ""
        title = self._ffmpeg_text(request.title[:42])
        subtitle = self._ffmpeg_text("\n".join(textwrap.wrap(shot.subtitle, width=18))[:140])
        shot_label = self._ffmpeg_text(f"Shot {shot.index} / {request.shot_count}")
        vf = (
            f"drawtext={font_option}text='{title}':"
            "fontcolor=white:fontsize=42:x=(w-text_w)/2:y=h*0.14,"
            f"drawtext={font_option}text='{subtitle}':"
            "fontcolor=white:fontsize=54:line_spacing=14:x=(w-text_w)/2:y=(h-text_h)/2,"
            f"drawtext={font_option}text='{shot_label}':"
            "fontcolor=0xFACC15:fontsize=34:x=42:y=h-110"
        )
        subprocess.run(
            [
                self.settings.ffmpeg_path,
                "-y",
                "-loglevel",
                "error",
                "-f",
                "lavfi",
                "-i",
                f"color=c={color}:s={size}:d={shot.duration_seconds}",
                "-vf",
                vf,
                "-c:v",
                "libx264",
                "-pix_fmt",
                "yuv420p",
                "-t",
                str(shot.duration_seconds),
                str(clip_path),
            ],
            check=True,
        )

    @staticmethod
    def _ffmpeg_text(value: str) -> str:
        return (
            value.replace("\\", "\\\\")
            .replace(":", "\\:")
            .replace("'", "\\'")
            .replace("%", "\\%")
        )

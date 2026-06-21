"""Configurable adapter for real async text-to-video HTTP APIs."""

from __future__ import annotations

import json
from pathlib import Path
import shlex
import subprocess
import time
from typing import Any
from urllib.error import HTTPError
from urllib.parse import urljoin
from urllib.request import Request, urlopen

from app.config import Settings
from app.models import GenerateRequest, StoryboardShot


class GenericHttpVideoProvider:
    id = "generic-http"

    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    def render(
        self,
        job_id: str,
        request: GenerateRequest,
        shots: list[StoryboardShot],
        output_dir: Path,
    ) -> Path:
        self._validate()
        job_dir = output_dir / job_id
        job_dir.mkdir(parents=True, exist_ok=True)

        if self.settings.video_api_mode == "single":
            video_url = self._submit_and_wait(self._single_prompt(request, shots), request, None)
            final_path = output_dir / f"{job_id}.mp4"
            self._download(video_url, final_path)
            return final_path

        clips: list[Path] = []
        for shot in shots:
            video_url = self._submit_and_wait(shot.visual_prompt, request, shot)
            clip_path = job_dir / f"shot-{shot.index:02d}.mp4"
            self._download(video_url, clip_path)
            clips.append(clip_path)

        final_path = output_dir / f"{job_id}.mp4"
        self._concat(clips, job_dir / "concat.txt", final_path)
        return final_path

    def _validate(self) -> None:
        missing = []
        if not self.settings.video_api_key:
            missing.append("VIDEO_API_KEY")
        if not self.settings.video_api_submit_url and not self.settings.video_api_base_url:
            missing.append("VIDEO_API_SUBMIT_URL or VIDEO_API_BASE_URL")
        if not self.settings.video_api_status_url:
            missing.append("VIDEO_API_STATUS_URL")
        if missing:
            raise RuntimeError(f"generic-http provider is missing: {', '.join(missing)}")

    def _submit_and_wait(
        self,
        prompt: str,
        request: GenerateRequest,
        shot: StoryboardShot | None,
    ) -> str:
        submit_payload = self._payload(prompt, request, shot)
        submit_data = self._json_request("POST", self._submit_url(), submit_payload)
        task_id = self._first_json_path(submit_data, self.settings.video_api_task_id_path)
        if not task_id:
            raise RuntimeError(
                f"Provider submit response did not include task id. "
                f"Configured path: {self.settings.video_api_task_id_path}"
            )

        deadline = time.monotonic() + self.settings.video_api_max_poll_seconds
        while time.monotonic() < deadline:
            status_data = self._status_request(str(task_id))
            status = str(
                self._first_json_path(status_data, self.settings.video_api_status_path) or ""
            ).lower()
            if status in self.settings.video_api_success_values:
                video_url = self._first_json_path(status_data, self.settings.video_api_video_url_path)
                if not video_url:
                    raise RuntimeError(
                        f"Provider task succeeded but no video URL was found. "
                        f"Configured path: {self.settings.video_api_video_url_path}"
                    )
                return str(video_url)
            if status in self.settings.video_api_failure_values:
                error_message = (
                    self._first_json_path(status_data, self.settings.video_api_error_path)
                    or "Provider task failed"
                )
                raise RuntimeError(str(error_message))
            time.sleep(self.settings.video_api_poll_interval_seconds)

        raise RuntimeError(f"Provider task timed out after {self.settings.video_api_max_poll_seconds}s")

    def _payload(
        self,
        prompt: str,
        request: GenerateRequest,
        shot: StoryboardShot | None,
    ) -> dict[str, Any]:
        payload = self._json_env(self.settings.video_api_extra_payload, "VIDEO_API_EXTRA_PAYLOAD_JSON")
        payload[self.settings.video_api_prompt_field] = prompt
        if self.settings.video_model:
            payload[self.settings.video_api_model_field] = self.settings.video_model
        payload.setdefault("aspect_ratio", request.aspect_ratio)
        payload.setdefault("duration", shot.duration_seconds if shot else request.duration_seconds)
        payload.setdefault("metadata", {})
        if isinstance(payload["metadata"], dict):
            payload["metadata"].update(
                {
                    "title": request.title,
                    "audience": request.audience,
                    "style": request.style,
                    "shot_index": shot.index if shot else None,
                }
            )
        return payload

    def _json_request(self, method: str, url: str, payload: dict[str, Any] | None = None) -> Any:
        body = json.dumps(payload).encode("utf-8") if payload is not None else None
        headers = self._headers()
        req = Request(url, data=body, headers=headers, method=method)
        try:
            with urlopen(req, timeout=self.settings.video_api_timeout_seconds) as response:
                raw = response.read().decode("utf-8")
        except HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")
            raise RuntimeError(f"Provider HTTP {exc.code}: {detail}") from exc
        return json.loads(raw) if raw else {}

    def _status_request(self, task_id: str) -> Any:
        url = self.settings.video_api_status_url.format(task_id=task_id)
        if not url.startswith(("http://", "https://")):
            url = urljoin(self.settings.video_api_base_url.rstrip("/") + "/", url.lstrip("/"))
        return self._json_request(self.settings.video_api_status_method, url)

    def _download(self, url: str, path: Path) -> None:
        req = Request(url, headers=self._headers(include_json=False), method="GET")
        try:
            with urlopen(req, timeout=self.settings.video_api_timeout_seconds) as response:
                path.write_bytes(response.read())
        except HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")
            raise RuntimeError(f"Provider media download HTTP {exc.code}: {detail}") from exc

    def _concat(self, clips: list[Path], list_file: Path, final_path: Path) -> None:
        list_file.write_text(
            "\n".join(f"file {shlex.quote(str(path.as_posix()))}" for path in clips),
            encoding="utf-8",
        )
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
                "-c:v",
                "libx264",
                "-pix_fmt",
                "yuv420p",
                "-c:a",
                "aac",
                "-movflags",
                "+faststart",
                str(final_path),
            ],
            check=True,
        )

    def _headers(self, include_json: bool = True) -> dict[str, str]:
        headers = self._json_env(self.settings.video_api_extra_headers, "VIDEO_API_EXTRA_HEADERS_JSON")
        if include_json:
            headers.setdefault("Content-Type", "application/json")
        if self.settings.video_api_key:
            auth_value = self.settings.video_api_key
            if self.settings.video_api_auth_scheme:
                auth_value = f"{self.settings.video_api_auth_scheme} {auth_value}"
            headers[self.settings.video_api_auth_header] = auth_value
        return {str(key): str(value) for key, value in headers.items()}

    def _submit_url(self) -> str:
        if self.settings.video_api_submit_url:
            if self.settings.video_api_submit_url.startswith(("http://", "https://")):
                return self.settings.video_api_submit_url
            return urljoin(
                self.settings.video_api_base_url.rstrip("/") + "/",
                self.settings.video_api_submit_url.lstrip("/"),
            )
        return self.settings.video_api_base_url

    @staticmethod
    def _first_json_path(data: Any, paths: str) -> Any:
        for path in [item.strip() for item in paths.split(",") if item.strip()]:
            value = data
            found = True
            for part in path.split("."):
                if isinstance(value, dict) and part in value:
                    value = value[part]
                elif isinstance(value, list) and part.isdigit() and int(part) < len(value):
                    value = value[int(part)]
                else:
                    found = False
                    break
            if found and value is not None:
                return value
        return None

    @staticmethod
    def _json_env(value: str, name: str) -> dict[str, Any]:
        try:
            parsed = json.loads(value or "{}")
        except json.JSONDecodeError as exc:
            raise RuntimeError(f"{name} must be valid JSON") from exc
        if not isinstance(parsed, dict):
            raise RuntimeError(f"{name} must be a JSON object")
        return parsed

    @staticmethod
    def _single_prompt(request: GenerateRequest, shots: list[StoryboardShot]) -> str:
        shot_lines = "\n".join(
            f"{shot.index}. {shot.visual_prompt} Narration: {shot.narration}" for shot in shots
        )
        return (
            f"Create a {request.duration_seconds}s {request.aspect_ratio} video titled "
            f"{request.title}. Style: {request.style}. Audience: {request.audience}.\n"
            f"Storyboard:\n{shot_lines}"
        )

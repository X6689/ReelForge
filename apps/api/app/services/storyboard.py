"""Deterministic storyboard builder for the no-key MVP path."""

from __future__ import annotations

import re

from app.models import StoryboardPreviewRequest, StoryboardShot


CAMERA_MOVES = [
    "slow push-in",
    "handheld follow",
    "clean product pan",
    "over-the-shoulder",
    "wide establishing shot",
    "tight detail shot",
    "gentle tilt up",
    "match cut",
]

TRANSITIONS = ["cut", "soft dissolve", "whip pan", "caption beat", "match cut"]


def _sentences(text: str) -> list[str]:
    parts = re.split(r"(?<=[。！？.!?])\s+|\n+", text.strip())
    cleaned = [part.strip(" -\t\r\n") for part in parts if part.strip()]
    if not cleaned:
        return []
    return cleaned


def _fit_count(parts: list[str], count: int, fallback: str) -> list[str]:
    if not parts:
        parts = [fallback]
    result = parts[:count]
    while len(result) < count:
        result.append(parts[len(result) % len(parts)])
    return result


def build_storyboard(request: StoryboardPreviewRequest) -> list[StoryboardShot]:
    source_text = request.script or request.idea
    beats = _fit_count(_sentences(source_text), request.shot_count, request.idea)
    base = request.duration_seconds // request.shot_count
    remainder = request.duration_seconds % request.shot_count

    shots: list[StoryboardShot] = []
    for index, beat in enumerate(beats, start=1):
        duration = base + (1 if index <= remainder else 0)
        clean_beat = beat[:180]
        title = f"Beat {index}: {clean_beat[:32]}".rstrip()
        visual_prompt = (
            f"{request.style}, {request.aspect_ratio} short-video frame, "
            f"clear subject, readable action, scene about: {clean_beat}"
        )
        narration = clean_beat
        subtitle = clean_beat[:52] + ("..." if len(clean_beat) > 52 else "")
        shots.append(
            StoryboardShot(
                index=index,
                title=title,
                duration_seconds=max(2, duration),
                visual_prompt=visual_prompt,
                narration=narration,
                subtitle=subtitle,
                camera=CAMERA_MOVES[(index - 1) % len(CAMERA_MOVES)],
                transition=TRANSITIONS[(index - 1) % len(TRANSITIONS)],
            )
        )
    return shots


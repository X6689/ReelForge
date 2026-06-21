"""Pydantic request and response models."""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


AspectRatio = Literal["9:16", "16:9", "1:1"]
JobStatus = Literal["queued", "storyboarding", "rendering", "completed", "failed"]


class GenerateRequest(BaseModel):
    title: str = Field(default="Untitled reel", min_length=1, max_length=120)
    idea: str = Field(..., min_length=4, max_length=2000)
    script: str | None = Field(default=None, max_length=8000)
    style: str = Field(default="clean cinematic", max_length=80)
    audience: str = Field(default="general viewers", max_length=80)
    aspect_ratio: AspectRatio = "9:16"
    duration_seconds: int = Field(default=18, ge=6, le=60)
    shot_count: int = Field(default=5, ge=2, le=10)
    provider: str = Field(default="demo", max_length=40)


class StoryboardShot(BaseModel):
    index: int
    title: str
    duration_seconds: int
    visual_prompt: str
    narration: str
    subtitle: str
    camera: str
    transition: str


class StoryboardPreviewRequest(BaseModel):
    title: str = "Untitled reel"
    idea: str = Field(..., min_length=4, max_length=2000)
    script: str | None = None
    style: str = "clean cinematic"
    audience: str = "general viewers"
    aspect_ratio: AspectRatio = "9:16"
    duration_seconds: int = Field(default=18, ge=6, le=60)
    shot_count: int = Field(default=5, ge=2, le=10)


class JobRead(BaseModel):
    id: str
    title: str
    idea: str
    script: str | None
    style: str
    audience: str
    aspect_ratio: AspectRatio
    duration_seconds: int
    shot_count: int
    provider: str
    status: JobStatus
    progress: int
    error: str | None
    output_url: str | None
    download_url: str | None
    shots: list[StoryboardShot]
    logs: list[str]
    created_at: datetime
    updated_at: datetime


class ProviderRead(BaseModel):
    id: str
    name: str
    configured: bool
    description: str


class ConfigRead(BaseModel):
    app_name: str
    app_version: str
    active_provider: str
    providers: list[ProviderRead]


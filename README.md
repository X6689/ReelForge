# ReelForge

ReelForge is a lightweight, local-first text-to-video workflow studio.

It is intentionally smaller than a full AI film production suite: paste an idea
or script, preview a storyboard, render a draft video, and download an MP4.
The default `demo` provider needs no API key and uses FFmpeg to create a
synthetic video, so contributors can try the full workflow immediately.

## What It Does

- Turns an idea or pasted script into a shot-by-shot storyboard.
- Runs video generation jobs with visible status, logs, retry, and delete.
- Exports an MP4 through a no-key local demo renderer.
- Keeps data local by default with SQLite and local file storage.
- Provides a simple provider contract for real text-to-video APIs.

## Quick Start

```bash
cp .env.example .env
docker compose up --build
```

Open:

- Web app: http://localhost:3000
- API docs: http://localhost:8000/docs

The first run uses `VIDEO_PROVIDER=demo`, so no model key is required.

## Local Development

Backend:

```bash
cd apps/api
python -m venv .venv
. .venv/bin/activate
pip install -e ".[dev]"
uvicorn app.main:app --reload --port 8000
```

Frontend:

```bash
cd apps/web
npm install
npm run dev
```

Open http://localhost:5173.

## Configuration

Copy `.env.example` to `.env`.

Required for the demo path:

```env
VIDEO_PROVIDER=demo
FFMPEG_PATH=ffmpeg
DATABASE_PATH=/app/data/reelforge.db
STORAGE_DIR=/app/storage
```

Optional for real providers:

```env
VIDEO_PROVIDER=generic-http
VIDEO_API_KEY=your-key
VIDEO_API_BASE_URL=https://provider.example.com
VIDEO_API_SUBMIT_URL=/v1/videos
VIDEO_API_STATUS_URL=/v1/videos/{task_id}
VIDEO_MODEL=your-model
```

`generic-http` supports the common async provider flow:

1. `POST VIDEO_API_SUBMIT_URL` with a prompt payload.
2. Read task id from `VIDEO_API_TASK_ID_PATH`.
3. Poll `VIDEO_API_STATUS_URL`, where `{task_id}` is replaced.
4. Treat values in `VIDEO_API_SUCCESS_VALUES` as done.
5. Read the final media URL from `VIDEO_API_VIDEO_URL_PATH`.
6. Download clips and stitch them into one MP4 with FFmpeg.

Different providers return different JSON shapes. Adjust the path variables
instead of changing app code when possible.

Example:

```env
VIDEO_PROVIDER=generic-http
VIDEO_API_KEY=sk-your-key
VIDEO_API_BASE_URL=https://api.vendor.example
VIDEO_API_SUBMIT_URL=/v1/video-generations
VIDEO_API_STATUS_URL=/v1/video-generations/{task_id}
VIDEO_API_PROMPT_FIELD=prompt
VIDEO_API_TASK_ID_PATH=data.id
VIDEO_API_STATUS_PATH=data.status
VIDEO_API_VIDEO_URL_PATH=data.assets.0.url
VIDEO_API_SUCCESS_VALUES=succeeded
VIDEO_API_FAILURE_VALUES=failed,canceled
VIDEO_API_EXTRA_PAYLOAD_JSON={"duration":5,"resolution":"720p"}
```

## Repository Layout

```text
apps/api/          FastAPI API, SQLite persistence, job runner, providers
apps/web/          React + Vite generation console
docs/              Architecture and launch notes
packages/providers Provider contract notes for future SDK extraction
```

See [docs/PROVIDERS.md](docs/PROVIDERS.md) for real video model connection
recipes.

## Roadmap

- V0.1: Local demo renderer, storyboard preview, MP4 export.
- V0.2: Real provider adapters, provider tests, better failure recovery.
- V0.3: TTS narration, captions, background music, cover generation.
- V0.4: Batch generation, reusable templates, cost controls.
- V1.0: Stable plugin SDK, hosted docs, example provider implementations.

## Open Source Notes

ReelForge does not ship model weights or bypass paid video APIs. Users are
responsible for the providers, keys, content rights, and platform policies they
choose to use.

License: MIT.

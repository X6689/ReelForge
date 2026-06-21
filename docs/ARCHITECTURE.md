# Architecture

ReelForge is designed for a small team or solo creator who wants a dependable
local workflow before adding heavier studio features.

## Runtime

```mermaid
flowchart LR
  UI["React web console"] --> API["FastAPI API"]
  API --> DB["SQLite jobs DB"]
  API --> Store["Local storage"]
  API --> Storyboard["Storyboard builder"]
  API --> Provider["Video provider"]
  Provider --> FFmpeg["FFmpeg demo renderer"]
  FFmpeg --> Store
```

## Job Flow

1. User submits an idea or script from the web console.
2. API creates a queued job in SQLite.
3. Background task builds a deterministic storyboard.
4. Provider renders clips and returns the final MP4 path.
5. API exposes preview and download URLs.

The demo provider creates synthetic clips locally. Real provider adapters should
keep the same high-level contract: accept a storyboard, produce one final MP4,
and report clear errors.

## Why SQLite First

SQLite keeps the first-run path simple. It is enough for a local creator tool
and small open-source demo. If hosted multi-user mode becomes important, move
jobs to Postgres and media to S3-compatible storage.

## Failure Handling

Generation is expected to fail sometimes. Provider adapters should:

- surface clear provider error messages
- store enough logs for debugging
- make retry safe
- avoid charging twice unless the user explicitly retries
- keep partial assets in a job-scoped directory

## Provider Adapter Checklist

- Validate API keys at startup or first request.
- Submit one shot or a batch according to the provider's API.
- Poll async jobs with provider-specific backoff.
- Download remote media into local storage.
- Normalize errors into user-readable messages.
- Add tests using mocked provider responses.


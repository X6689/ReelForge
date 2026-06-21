# Connecting A Real Video Model

Most video generation APIs are asynchronous:

```text
submit prompt -> task id -> poll task id -> video url -> download MP4
```

ReelForge's `generic-http` provider implements that flow with environment
variables.

## 1. Choose Provider Mode

Use `per-shot` when the provider generates short clips from one prompt:

```env
VIDEO_API_MODE=per-shot
```

ReelForge will submit every storyboard shot, download each clip, then stitch the
clips into one MP4 with FFmpeg.

Use `single` when the provider can generate a complete video from one long
storyboard prompt:

```env
VIDEO_API_MODE=single
```

## 2. Map Submit Endpoint

```env
VIDEO_PROVIDER=generic-http
VIDEO_API_KEY=your-provider-key
VIDEO_API_BASE_URL=https://api.vendor.example
VIDEO_API_SUBMIT_URL=/v1/videos
VIDEO_API_PROMPT_FIELD=prompt
VIDEO_MODEL=vendor-video-model
```

The submit payload defaults to:

```json
{
  "prompt": "shot prompt",
  "model": "vendor-video-model",
  "aspect_ratio": "9:16",
  "duration": 5,
  "metadata": {
    "title": "Project title",
    "audience": "solo creators",
    "style": "clean cinematic",
    "shot_index": 1
  }
}
```

Add provider-specific fields with:

```env
VIDEO_API_EXTRA_PAYLOAD_JSON={"resolution":"720p","seed":1234}
```

## 3. Map Task Id

If submit returns:

```json
{
  "data": {
    "id": "task_123"
  }
}
```

use:

```env
VIDEO_API_TASK_ID_PATH=data.id
```

Multiple fallback paths are comma-separated:

```env
VIDEO_API_TASK_ID_PATH=id,data.id,task_id,data.task_id
```

## 4. Map Poll Endpoint

```env
VIDEO_API_STATUS_URL=/v1/videos/{task_id}
VIDEO_API_STATUS_METHOD=GET
VIDEO_API_STATUS_PATH=data.status
```

Success and failure values are configurable:

```env
VIDEO_API_SUCCESS_VALUES=succeeded,success,completed,done
VIDEO_API_FAILURE_VALUES=failed,error,canceled,cancelled
```

## 5. Map Video URL

If status returns:

```json
{
  "data": {
    "status": "succeeded",
    "assets": [
      {
        "url": "https://cdn.vendor.example/video.mp4"
      }
    ]
  }
}
```

use:

```env
VIDEO_API_VIDEO_URL_PATH=data.assets.0.url
```

## 6. Auth Variants

Bearer token:

```env
VIDEO_API_AUTH_HEADER=Authorization
VIDEO_API_AUTH_SCHEME=Bearer
```

Raw API key header:

```env
VIDEO_API_AUTH_HEADER=X-API-Key
VIDEO_API_AUTH_SCHEME=
```

Extra headers:

```env
VIDEO_API_EXTRA_HEADERS_JSON={"X-Client":"ReelForge"}
```

## 7. When To Write A Custom Provider

Use `generic-http` first. Write a custom provider when the API requires:

- multipart uploads
- signed URLs
- websocket events
- multiple status endpoints
- first-frame image upload before video generation
- provider-specific safety review steps

Custom providers should keep the same `render(...) -> Path` contract.


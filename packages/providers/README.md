# Provider Contract

Provider adapters live in `apps/api/app/providers`.

`generic-http` already implements a configurable async adapter for APIs shaped
like submit, poll, download. Use it before writing a custom provider.

A provider receives:

- job id
- user request
- storyboard shots
- output directory

It returns:

- a local MP4 path

Minimal Python shape:

```python
class MyProvider:
    id = "my-provider"

    def render(self, job_id, request, shots, output_dir):
        # submit provider jobs
        # poll until ready
        # download clips
        # stitch or return final video
        return output_dir / f"{job_id}.mp4"
```

Real providers usually need three internal steps:

1. `submit(prompt, options) -> remote_task_id`
2. `poll(remote_task_id) -> remote_media_url`
3. `download(remote_media_url) -> local_clip_path`

Keep provider-specific quirks inside the adapter so the UI and API job model
stay stable.

## Generic HTTP Environment

```env
VIDEO_PROVIDER=generic-http
VIDEO_API_KEY=...
VIDEO_API_BASE_URL=https://api.vendor.example
VIDEO_API_SUBMIT_URL=/v1/videos
VIDEO_API_STATUS_URL=/v1/videos/{task_id}
VIDEO_API_TASK_ID_PATH=data.id
VIDEO_API_STATUS_PATH=data.status
VIDEO_API_VIDEO_URL_PATH=data.output.video_url
```

If the provider can generate one complete video from a long storyboard prompt,
set:

```env
VIDEO_API_MODE=single
```

Otherwise keep the default `per-shot`; ReelForge will generate one clip per
shot and stitch the clips together with FFmpeg.

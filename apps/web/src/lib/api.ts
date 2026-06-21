export const API_BASE = import.meta.env.VITE_API_BASE_URL ?? 'http://localhost:8000'

export type AspectRatio = '9:16' | '16:9' | '1:1'
export type JobStatus = 'queued' | 'storyboarding' | 'rendering' | 'completed' | 'failed'

export type GenerateRequest = {
  title: string
  idea: string
  script?: string | null
  style: string
  audience: string
  aspect_ratio: AspectRatio
  duration_seconds: number
  shot_count: number
  provider: string
}

export type StoryboardShot = {
  index: number
  title: string
  duration_seconds: number
  visual_prompt: string
  narration: string
  subtitle: string
  camera: string
  transition: string
}

export type Job = GenerateRequest & {
  id: string
  status: JobStatus
  progress: number
  error: string | null
  output_url: string | null
  download_url: string | null
  shots: StoryboardShot[]
  logs: string[]
  created_at: string
  updated_at: string
}

export type Provider = {
  id: string
  name: string
  configured: boolean
  description: string
}

export type AppConfig = {
  app_name: string
  app_version: string
  active_provider: string
  providers: Provider[]
}

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, {
    headers: {
      'Content-Type': 'application/json',
      ...(options?.headers ?? {}),
    },
    ...options,
  })

  if (!response.ok) {
    const detail = await response.text()
    throw new Error(detail || `Request failed: ${response.status}`)
  }
  if (response.status === 204) {
    return undefined as T
  }
  return response.json() as Promise<T>
}

export const api = {
  config: () => request<AppConfig>('/api/config'),
  jobs: () => request<Job[]>('/api/jobs'),
  preview: (payload: GenerateRequest) =>
    request<StoryboardShot[]>('/api/storyboard/preview', {
      method: 'POST',
      body: JSON.stringify(payload),
    }),
  createJob: (payload: GenerateRequest) =>
    request<Job>('/api/jobs', {
      method: 'POST',
      body: JSON.stringify(payload),
    }),
  getJob: (id: string) => request<Job>(`/api/jobs/${id}`),
  retryJob: (id: string) => request<Job>(`/api/jobs/${id}/retry`, { method: 'POST' }),
  deleteJob: (id: string) => request<void>(`/api/jobs/${id}`, { method: 'DELETE' }),
}

export function mediaUrl(path: string | null): string | null {
  if (!path) return null
  return `${API_BASE}${path}`
}


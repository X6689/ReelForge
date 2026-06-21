import { useEffect, useMemo, useState } from 'react'
import { GeneratorForm } from './components/GeneratorForm'
import { JobQueue } from './components/JobQueue'
import { OutputPanel } from './components/OutputPanel'
import { StoryboardPreview } from './components/StoryboardPreview'
import { api, type AppConfig, type GenerateRequest, type Job, type StoryboardShot } from './lib/api'

const defaultRequest: GenerateRequest = {
  title: 'One note to one reel',
  idea: 'A solo creator pastes a messy product note, ReelForge turns it into a clear short video plan, renders a draft, and exports an MP4.',
  script: null,
  style: 'clean cinematic',
  audience: 'solo creators',
  aspect_ratio: '9:16',
  duration_seconds: 18,
  shot_count: 5,
  provider: 'demo',
}

export default function App() {
  const [request, setRequest] = useState<GenerateRequest>(defaultRequest)
  const [config, setConfig] = useState<AppConfig | null>(null)
  const [jobs, setJobs] = useState<Job[]>([])
  const [selectedId, setSelectedId] = useState<string | null>(null)
  const [preview, setPreview] = useState<StoryboardShot[]>([])
  const [busy, setBusy] = useState(false)
  const [notice, setNotice] = useState<string | null>(null)

  const selectedJob = useMemo(
    () => jobs.find((job) => job.id === selectedId) ?? jobs[0] ?? null,
    [jobs, selectedId],
  )

  useEffect(() => {
    void bootstrap()
    const timer = window.setInterval(() => {
      void refreshJobs()
    }, 2200)
    return () => window.clearInterval(timer)
  }, [])

  async function bootstrap() {
    try {
      const [nextConfig, nextJobs] = await Promise.all([api.config(), api.jobs()])
      setConfig(nextConfig)
      setJobs(nextJobs)
      setSelectedId(nextJobs[0]?.id ?? null)
      setRequest((current) => ({ ...current, provider: nextConfig.active_provider || 'demo' }))
    } catch (error) {
      setNotice(readError(error))
    }
  }

  async function refreshJobs() {
    try {
      const nextJobs = await api.jobs()
      setJobs(nextJobs)
    } catch {
      // Keep the interface calm during transient API startup.
    }
  }

  async function previewStoryboard() {
    setBusy(true)
    setNotice(null)
    try {
      setPreview(await api.preview(request))
    } catch (error) {
      setNotice(readError(error))
    } finally {
      setBusy(false)
    }
  }

  async function submitJob() {
    setBusy(true)
    setNotice(null)
    try {
      const job = await api.createJob(request)
      setJobs((current) => [job, ...current.filter((item) => item.id !== job.id)])
      setSelectedId(job.id)
      setPreview(job.shots)
      window.setTimeout(() => {
        void refreshJobs()
      }, 800)
    } catch (error) {
      setNotice(readError(error))
    } finally {
      setBusy(false)
    }
  }

  async function retryJob(id: string) {
    setNotice(null)
    try {
      const job = await api.retryJob(id)
      setJobs((current) => current.map((item) => (item.id === id ? job : item)))
      setSelectedId(id)
    } catch (error) {
      setNotice(readError(error))
    }
  }

  async function deleteJob(id: string) {
    setNotice(null)
    try {
      await api.deleteJob(id)
      setJobs((current) => current.filter((job) => job.id !== id))
      if (selectedId === id) {
        setSelectedId(null)
      }
    } catch (error) {
      setNotice(readError(error))
    }
  }

  const storyboard = selectedJob?.shots.length ? selectedJob.shots : preview

  return (
    <main className="app-shell">
      <div className="top-strip">
        <div>
          <span className="product-mark">RF</span>
          <strong>Local-first text-to-video studio</strong>
        </div>
        <p>{config?.providers.find((provider) => provider.id === request.provider)?.description ?? 'Demo renderer ready.'}</p>
      </div>

      {notice ? <div className="notice">{notice}</div> : null}

      <div className="workspace-grid">
        <GeneratorForm
          value={request}
          providers={config?.providers ?? [{ id: 'demo', name: 'Demo FFmpeg renderer', configured: true, description: '' }]}
          busy={busy}
          onChange={setRequest}
          onPreview={previewStoryboard}
          onSubmit={submitJob}
        />

        <div className="middle-column">
          <StoryboardPreview shots={storyboard} />
          <JobQueue
            jobs={jobs}
            selectedId={selectedJob?.id ?? null}
            onSelect={setSelectedId}
            onRetry={retryJob}
            onDelete={deleteJob}
          />
        </div>

        <OutputPanel job={selectedJob} config={config} />
      </div>
    </main>
  )
}

function readError(error: unknown): string {
  if (error instanceof Error) return error.message
  return 'Something went wrong.'
}


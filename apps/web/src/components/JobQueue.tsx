import { AlertTriangle, CheckCircle2, Loader2, RefreshCw, Trash2 } from 'lucide-react'
import type { Job } from '../lib/api'

type Props = {
  jobs: Job[]
  selectedId: string | null
  onSelect: (id: string) => void
  onRetry: (id: string) => void
  onDelete: (id: string) => void
}

const statusCopy: Record<Job['status'], string> = {
  queued: 'Queued',
  storyboarding: 'Storyboarding',
  rendering: 'Rendering',
  completed: 'Completed',
  failed: 'Failed',
}

export function JobQueue({ jobs, selectedId, onSelect, onRetry, onDelete }: Props) {
  return (
    <section className="panel queue-panel" aria-label="Generation jobs">
      <div className="panel-heading compact">
        <div>
          <p className="eyebrow">Tasks</p>
          <h2>{jobs.length ? `${jobs.length} jobs` : 'No jobs'}</h2>
        </div>
        <Loader2 aria-hidden="true" size={24} />
      </div>

      <div className="job-list">
        {jobs.length === 0 ? (
          <p className="muted">Generated videos will appear here with progress, logs, and download links.</p>
        ) : (
          jobs.map((job) => (
            <article
              className={`job-item ${selectedId === job.id ? 'selected' : ''}`}
              key={job.id}
              onClick={() => onSelect(job.id)}
            >
              <div className="job-topline">
                <strong>{job.title}</strong>
                <StatusBadge status={job.status} />
              </div>
              <div className="progress-track" aria-label={`${job.progress}%`}>
                <span style={{ width: `${job.progress}%` }} />
              </div>
              <div className="job-actions">
                <button title="Retry job" type="button" onClick={(event) => {
                  event.stopPropagation()
                  onRetry(job.id)
                }}>
                  <RefreshCw size={16} />
                </button>
                <button title="Delete job" type="button" onClick={(event) => {
                  event.stopPropagation()
                  onDelete(job.id)
                }}>
                  <Trash2 size={16} />
                </button>
              </div>
              {job.error ? <p className="error-line">{job.error}</p> : null}
            </article>
          ))
        )}
      </div>
    </section>
  )
}

function StatusBadge({ status }: { status: Job['status'] }) {
  const icon =
    status === 'completed' ? (
      <CheckCircle2 size={14} />
    ) : status === 'failed' ? (
      <AlertTriangle size={14} />
    ) : (
      <Loader2 size={14} />
    )

  return (
    <span className={`status-badge ${status}`}>
      {icon}
      {statusCopy[status]}
    </span>
  )
}


import { Download, FileVideo, Settings } from 'lucide-react'
import type { AppConfig, Job } from '../lib/api'
import { mediaUrl, API_BASE } from '../lib/api'

type Props = {
  job: Job | null
  config: AppConfig | null
}

export function OutputPanel({ job, config }: Props) {
  const videoSrc = mediaUrl(job?.output_url ?? null)
  const downloadHref = job?.download_url ? `${API_BASE}${job.download_url}` : null

  return (
    <section className="panel output-panel" aria-label="Output video">
      <div className="panel-heading compact">
        <div>
          <p className="eyebrow">Output</p>
          <h2>{job ? job.title : 'Select a job'}</h2>
        </div>
        <FileVideo aria-hidden="true" size={24} />
      </div>

      <div className="video-frame">
        {videoSrc ? (
          <video src={videoSrc} controls />
        ) : (
          <div className="video-placeholder">
            <FileVideo size={42} />
            <p>Completed MP4 previews appear here.</p>
          </div>
        )}
      </div>

      <div className="output-actions">
        <a className={`download-link ${downloadHref ? '' : 'disabled'}`} href={downloadHref ?? '#'} download>
          <Download size={18} />
          Download MP4
        </a>
      </div>

      <div className="runtime-box">
        <div className="runtime-title">
          <Settings size={18} />
          Runtime
        </div>
        <p>API: {API_BASE}</p>
        <p>Provider: {config?.active_provider ?? 'demo'}</p>
        <p>Version: {config?.app_version ?? '0.1.0'}</p>
      </div>

      {job?.logs?.length ? (
        <div className="log-box">
          {job.logs.slice(-6).map((line, index) => (
            <code key={`${line}-${index}`}>{line}</code>
          ))}
        </div>
      ) : null}
    </section>
  )
}


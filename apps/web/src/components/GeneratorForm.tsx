import { Film, ListChecks, Play, WandSparkles } from 'lucide-react'
import type { AspectRatio, GenerateRequest, Provider } from '../lib/api'

type Props = {
  value: GenerateRequest
  providers: Provider[]
  busy: boolean
  onChange: (next: GenerateRequest) => void
  onPreview: () => void
  onSubmit: () => void
}

const styles = [
  'clean cinematic',
  'documentary realistic',
  'bright product demo',
  'vertical drama',
  'minimal educational',
]

export function GeneratorForm({ value, providers, busy, onChange, onPreview, onSubmit }: Props) {
  const patch = <K extends keyof GenerateRequest>(key: K, nextValue: GenerateRequest[K]) => {
    onChange({ ...value, [key]: nextValue })
  }

  return (
    <section className="panel generator-panel" aria-label="Video generator">
      <div className="panel-heading">
        <div>
          <p className="eyebrow">Text to video</p>
          <h1>ReelForge</h1>
        </div>
        <Film aria-hidden="true" size={28} />
      </div>

      <label>
        <span>Title</span>
        <input
          value={value.title}
          maxLength={120}
          onChange={(event) => patch('title', event.target.value)}
          placeholder="Launch teaser for a new desk lamp"
        />
      </label>

      <label>
        <span>Idea</span>
        <textarea
          value={value.idea}
          rows={5}
          onChange={(event) => patch('idea', event.target.value)}
          placeholder="A creator turns a rough product note into a crisp 20-second vertical video."
        />
      </label>

      <label>
        <span>Optional script</span>
        <textarea
          value={value.script ?? ''}
          rows={4}
          onChange={(event) => patch('script', event.target.value || null)}
          placeholder="Paste a script to control the exact beats. Leave empty to storyboard from the idea."
        />
      </label>

      <div className="field-grid">
        <label>
          <span>Style</span>
          <select value={value.style} onChange={(event) => patch('style', event.target.value)}>
            {styles.map((style) => (
              <option key={style} value={style}>
                {style}
              </option>
            ))}
          </select>
        </label>

        <label>
          <span>Audience</span>
          <input
            value={value.audience}
            onChange={(event) => patch('audience', event.target.value)}
            placeholder="solo creators"
          />
        </label>

        <label>
          <span>Ratio</span>
          <select
            value={value.aspect_ratio}
            onChange={(event) => patch('aspect_ratio', event.target.value as AspectRatio)}
          >
            <option value="9:16">9:16 vertical</option>
            <option value="16:9">16:9 landscape</option>
            <option value="1:1">1:1 square</option>
          </select>
        </label>

        <label>
          <span>Provider</span>
          <select value={value.provider} onChange={(event) => patch('provider', event.target.value)}>
            {providers.map((provider) => (
              <option key={provider.id} value={provider.id}>
                {provider.name}
              </option>
            ))}
          </select>
        </label>
      </div>

      <div className="range-row">
        <label>
          <span>Duration: {value.duration_seconds}s</span>
          <input
            type="range"
            min="6"
            max="60"
            value={value.duration_seconds}
            onChange={(event) => patch('duration_seconds', Number(event.target.value))}
          />
        </label>
        <label>
          <span>Shots: {value.shot_count}</span>
          <input
            type="range"
            min="2"
            max="10"
            value={value.shot_count}
            onChange={(event) => patch('shot_count', Number(event.target.value))}
          />
        </label>
      </div>

      <div className="action-row">
        <button className="secondary" type="button" onClick={onPreview} disabled={busy || value.idea.length < 4}>
          <ListChecks size={18} />
          Preview storyboard
        </button>
        <button className="primary" type="button" onClick={onSubmit} disabled={busy || value.idea.length < 4}>
          {busy ? <WandSparkles size={18} /> : <Play size={18} />}
          Generate MP4
        </button>
      </div>
    </section>
  )
}


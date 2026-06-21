import { Clapperboard, WandSparkles } from 'lucide-react'
import type { StoryboardShot } from '../lib/api'

type Props = {
  shots: StoryboardShot[]
}

export function StoryboardPreview({ shots }: Props) {
  return (
    <section className="panel storyboard-panel" aria-label="Storyboard preview">
      <div className="panel-heading compact">
        <div>
          <p className="eyebrow">Storyboard</p>
          <h2>{shots.length ? `${shots.length} planned shots` : 'No preview yet'}</h2>
        </div>
        <Clapperboard aria-hidden="true" size={24} />
      </div>

      {shots.length === 0 ? (
        <div className="empty-state">
          <WandSparkles size={24} />
          <p>Preview a storyboard or generate a video to see the shot list here.</p>
        </div>
      ) : (
        <div className="shot-list">
          {shots.map((shot) => (
            <article className="shot-card" key={shot.index}>
              <div className="shot-index">{shot.index}</div>
              <div>
                <h3>{shot.title}</h3>
                <p>{shot.visual_prompt}</p>
                <dl>
                  <div>
                    <dt>Camera</dt>
                    <dd>{shot.camera}</dd>
                  </div>
                  <div>
                    <dt>Time</dt>
                    <dd>{shot.duration_seconds}s</dd>
                  </div>
                  <div>
                    <dt>Transition</dt>
                    <dd>{shot.transition}</dd>
                  </div>
                </dl>
              </div>
            </article>
          ))}
        </div>
      )}
    </section>
  )
}


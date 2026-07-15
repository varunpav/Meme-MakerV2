import { useEffect, useState } from 'react'

function timeAgo(iso) {
  const seconds = Math.floor((Date.now() - new Date(iso)) / 1000)
  if (seconds < 60) return 'just now'
  const minutes = Math.floor(seconds / 60)
  if (minutes < 60) return `${minutes}m ago`
  const hours = Math.floor(minutes / 60)
  if (hours < 24) return `${hours}h ago`
  return `${Math.floor(hours / 24)}d ago`
}

export default function SocialPage() {
  const [memes, setMemes] = useState(null) // null = loading
  const [expandedId, setExpandedId] = useState(null)

  useEffect(() => {
    fetch('/api/social')
      .then((r) => r.json())
      .then((data) => setMemes(data.memes))
      .catch(() => setMemes([]))
  }, [])

  return (
    <section className="social">
      <div className="gallery-header">
        <h2>Social</h2>
        <p className="gallery-note">
          the 10 most recent published memes — newest first (ELO ranking soon)
        </p>
      </div>
      {memes === null ? (
        <p className="empty">Loading…</p>
      ) : memes.length === 0 ? (
        <p className="empty">Nothing published yet — be the first!</p>
      ) : (
        <ol className="social-list">
          {memes.map((m, i) => {
            const expanded = expandedId === m.id
            return (
              <li
                key={m.id}
                className={`social-card${expanded ? ' expanded' : ''}`}
              >
                <span className="rank">#{i + 1}</span>
                <img
                  src={m.image_url}
                  alt={m.title}
                  loading="lazy"
                  title={expanded ? 'Click to shrink' : 'Click to expand'}
                  onClick={() => setExpandedId(expanded ? null : m.id)}
                />
                <div className="social-meta">
                  <span className="social-title">{m.title}</span>
                  <span className="social-byline">
                    by {m.author} · {timeAgo(m.published_at)}
                  </span>
                </div>
              </li>
            )
          })}
        </ol>
      )}
    </section>
  )
}

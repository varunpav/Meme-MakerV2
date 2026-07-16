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

export default function LeaderboardPage() {
  const [memes, setMemes] = useState(null) // null = loading
  const [expandedId, setExpandedId] = useState(null)

  useEffect(() => {
    fetch('/api/leaderboard')
      .then((r) => r.json())
      .then((data) => setMemes(data.memes))
      .catch(() => setMemes([]))
  }, [])

  return (
    <section className="social">
      <div className="gallery-header">
        <h2>Leaderboard</h2>
        <p className="gallery-note">
          top 10 by combined score — star rating % averaged with ELO vs. the
          pool average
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
                  <span className="social-score">
                    score <strong>{m.score.toFixed(1)}%</strong> · ★{' '}
                    {m.stars != null ? m.stars.toFixed(1) : '–'} (
                    {m.rating_count}) · ELO {m.elo}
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

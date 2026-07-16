import { useCallback, useEffect, useState } from 'react'

import Lightbox from './Lightbox.jsx'

export default function RankPage() {
  const [pair, setPair] = useState(null) // null = loading, [] = not enough
  const [note, setNote] = useState('')
  const [zoomed, setZoomed] = useState(null)

  const loadPair = useCallback(() => {
    fetch('/api/rating/matchup')
      .then((r) => r.json())
      .then((data) => setPair(data.memes))
      .catch(() => setPair([]))
  }, [])

  useEffect(() => {
    loadPair()
  }, [loadPair])

  const vote = async (winner, loser) => {
    const res = await fetch('/api/rating/matchup', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ winner_id: winner.id, loser_id: loser.id }),
    })
    if (res.ok) {
      const data = await res.json()
      setNote(
        `"${data.winner.title}" wins! ELO ${data.winner.elo} vs ${data.loser.elo}`,
      )
      loadPair()
    }
  }

  return (
    <section className="rank-page">
      <div className="gallery-header">
        <h2>Head to head</h2>
        <p className="gallery-note">
          pick the funnier meme — ELO decides · click the image to see it
          full-size
        </p>
      </div>
      {pair === null ? (
        <p className="empty">Loading…</p>
      ) : pair.length < 2 ? (
        <p className="empty">
          Publish at least two memes to start a matchup.
        </p>
      ) : (
        <>
          <div className="matchup">
            {pair.map((m, i) => (
              <div key={`${m.id}-${i}`} className="matchup-card">
                <img
                  src={m.image_url}
                  alt={m.title}
                  className="zoomable"
                  title="Click to see full-size"
                  onClick={() => setZoomed({ src: m.image_url, alt: m.title })}
                />
                <button
                  className="matchup-pick"
                  onClick={() => vote(m, pair[1 - i])}
                  title="This one wins"
                >
                  <span className="social-title">{m.title}</span>
                  <span className="social-byline">
                    by {m.author} · ELO {m.elo}
                  </span>
                  <span className="matchup-pick-cta">Pick this one</span>
                </button>
              </div>
            ))}
            <span className="vs">VS</span>
          </div>
          {note && <p className="status">{note}</p>}
        </>
      )}
      <Lightbox image={zoomed} onClose={() => setZoomed(null)} />
    </section>
  )
}

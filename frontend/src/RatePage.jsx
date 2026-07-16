import { useCallback, useEffect, useState } from 'react'

import Lightbox from './Lightbox.jsx'

function Stars({ mine, onRate }) {
  const [hover, setHover] = useState(null)
  const value = hover ?? mine ?? 0
  return (
    <span
      className="stars"
      aria-label="rate this meme"
      onMouseLeave={() => setHover(null)}
    >
      {[1, 2, 3, 4, 5].map((i) => {
        const width = value >= i ? '100%' : value >= i - 0.5 ? '50%' : '0%'
        return (
          <span key={i} className="star">
            ★
            <span className="fill" style={{ width }}>
              ★
            </span>
            <button
              className="half left"
              title={`${i - 0.5} stars`}
              onMouseEnter={() => setHover(i - 0.5)}
              onClick={() => onRate(i - 0.5)}
            />
            <button
              className="half right"
              title={`${i} stars`}
              onMouseEnter={() => setHover(i)}
              onClick={() => onRate(i)}
            />
          </span>
        )
      })}
      {hover != null && <span className="stars-preview">{hover}★</span>}
    </span>
  )
}

export default function RatePage() {
  const [memes, setMemes] = useState([])
  const [index, setIndex] = useState(0)
  const [zoomed, setZoomed] = useState(null)

  const loadMemes = useCallback(() => {
    fetch('/api/rating/memes')
      .then((r) => r.json())
      .then((data) => {
        setMemes(data.memes)
        setIndex((i) => Math.min(i, Math.max(0, data.memes.length - 1)))
      })
      .catch(() => {})
  }, [])

  useEffect(() => {
    loadMemes()
  }, [loadMemes])

  const rate = async (meme, value) => {
    const res = await fetch('/api/rating/stars', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ meme_id: meme.id, value }),
    })
    if (res.ok) {
      const updated = await res.json()
      setMemes((all) => all.map((m) => (m.id === updated.id ? updated : m)))
    }
  }

  const prev = () => setIndex((i) => (i - 1 + memes.length) % memes.length)
  const next = () => setIndex((i) => (i + 1) % memes.length)
  const meme = memes[index]

  return (
    <section className="rate-page">
      <div className="gallery-header">
        <h2>Star ratings</h2>
        <p className="gallery-note">
          rate published memes, half-star steps — click the image to see it
          full-size
        </p>
      </div>
      {memes.length === 0 ? (
        <p className="empty">Nothing published yet.</p>
      ) : (
        <div className="rate-carousel">
          <button
            className="carousel-arrow"
            onClick={prev}
            disabled={memes.length < 2}
            aria-label="Previous meme"
          >
            ‹
          </button>

          <figure className="card rate-card">
            <img
              src={meme.image_url}
              alt={meme.title}
              className="zoomable"
              title="Click to see full-size"
              onClick={() => setZoomed({ src: meme.image_url, alt: meme.title })}
            />
            <figcaption className="rate-caption">
              <span className="social-title">{meme.title}</span>
              <span className="social-byline">
                ★ {meme.stars != null ? meme.stars.toFixed(1) : '–'} (
                {meme.rating_count}) · ELO {meme.elo} · score{' '}
                {meme.score.toFixed(1)}%
              </span>
              <Stars mine={meme.my_rating} onRate={(v) => rate(meme, v)} />
              <span className="carousel-index">
                {index + 1} / {memes.length}
              </span>
            </figcaption>
          </figure>

          <button
            className="carousel-arrow"
            onClick={next}
            disabled={memes.length < 2}
            aria-label="Next meme"
          >
            ›
          </button>
        </div>
      )}
      <Lightbox image={zoomed} onClose={() => setZoomed(null)} />
    </section>
  )
}

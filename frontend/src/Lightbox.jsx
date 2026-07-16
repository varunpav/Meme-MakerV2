import { useEffect } from 'react'

export default function Lightbox({ image, onClose }) {
  useEffect(() => {
    if (!image) return
    const onKey = (e) => e.key === 'Escape' && onClose()
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [image, onClose])

  if (!image) return null

  return (
    <div className="lightbox-overlay" onClick={onClose}>
      <img src={image.src} alt={image.alt} className="lightbox-img" />
      <button className="lightbox-close" onClick={onClose} aria-label="Close">
        ✕
      </button>
    </div>
  )
}

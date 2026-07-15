import { useCallback, useEffect, useRef, useState } from 'react'

const MAX_DIMENSION = 1600
const MEME_FONT = 'Impact, "Arial Black", "Anton", sans-serif'

function wrapText(ctx, text, maxWidth) {
  const words = text.split(/\s+/).filter(Boolean)
  const lines = []
  let line = ''
  for (const word of words) {
    const candidate = line ? `${line} ${word}` : word
    if (ctx.measureText(candidate).width > maxWidth && line) {
      lines.push(line)
      line = word
    } else {
      line = candidate
    }
  }
  if (line) lines.push(line)
  return lines
}

function drawCaption(ctx, text, canvas, fontSize, position) {
  if (!text.trim()) return
  ctx.font = `900 ${fontSize}px ${MEME_FONT}`
  ctx.textAlign = 'center'
  ctx.textBaseline = 'top'
  ctx.lineJoin = 'round'
  ctx.fillStyle = '#ffffff'
  ctx.strokeStyle = '#000000'
  ctx.lineWidth = Math.max(2, Math.round(fontSize * 0.09))

  const pad = Math.round(canvas.height * 0.03)
  const lineHeight = Math.round(fontSize * 1.12)
  const lines = wrapText(ctx, text.toUpperCase(), canvas.width * 0.92)
  const blockTop =
    position === 'top' ? pad : canvas.height - pad - lines.length * lineHeight

  lines.forEach((line, i) => {
    const y = blockTop + i * lineHeight
    ctx.strokeText(line, canvas.width / 2, y)
    ctx.fillText(line, canvas.width / 2, y)
  })
}

function drawMeme(canvas, image, topText, bottomText, textScale) {
  const scale = Math.min(1, MAX_DIMENSION / Math.max(image.width, image.height))
  canvas.width = Math.round(image.width * scale)
  canvas.height = Math.round(image.height * scale)

  const ctx = canvas.getContext('2d')
  ctx.drawImage(image, 0, 0, canvas.width, canvas.height)

  const fontSize = Math.max(18, Math.round(canvas.width * 0.09 * textScale))
  drawCaption(ctx, topText, canvas, fontSize, 'top')
  drawCaption(ctx, bottomText, canvas, fontSize, 'bottom')
}

export default function App() {
  const canvasRef = useRef(null)
  const fileInputRef = useRef(null)
  const [image, setImage] = useState(null)
  const [topText, setTopText] = useState('')
  const [bottomText, setBottomText] = useState('')
  const [title, setTitle] = useState('')
  const [textScale, setTextScale] = useState(1)
  const [memes, setMemes] = useState([])
  const [status, setStatus] = useState('')
  const [copiedId, setCopiedId] = useState(null)

  const loadFile = useCallback((file) => {
    if (!file || !file.type.startsWith('image/')) return
    const url = URL.createObjectURL(file)
    const img = new Image()
    img.onload = () => {
      setImage(img)
      URL.revokeObjectURL(url)
    }
    img.src = url
  }, [])

  // paste anywhere on the page
  useEffect(() => {
    const onPaste = (e) => {
      const item = [...(e.clipboardData?.items ?? [])].find((i) =>
        i.type.startsWith('image/'),
      )
      if (item) {
        loadFile(item.getAsFile())
        e.preventDefault()
      }
    }
    window.addEventListener('paste', onPaste)
    return () => window.removeEventListener('paste', onPaste)
  }, [loadFile])

  // redraw on any change
  useEffect(() => {
    if (image && canvasRef.current) {
      drawMeme(canvasRef.current, image, topText, bottomText, textScale)
    }
  }, [image, topText, bottomText, textScale])

  const refreshGallery = useCallback(async () => {
    try {
      const res = await fetch('/api/memes')
      const data = await res.json()
      setMemes(data.memes)
    } catch {
      setStatus('Could not reach the backend — is Flask running?')
    }
  }, [])

  useEffect(() => {
    refreshGallery()
  }, [refreshGallery])

  const flash = (msg) => {
    setStatus(msg)
    setTimeout(() => setStatus(''), 3000)
  }

  const saveMeme = () => {
    canvasRef.current.toBlob(async (blob) => {
      const form = new FormData()
      form.append('image', blob, 'meme.png')
      form.append('title', title)
      const res = await fetch('/api/memes', { method: 'POST', body: form })
      if (res.ok) {
        flash('Saved to gallery!')
        refreshGallery()
      } else {
        flash('Save failed — is the backend running?')
      }
    }, 'image/png')
  }

  const downloadMeme = () => {
    const a = document.createElement('a')
    a.href = canvasRef.current.toDataURL('image/png')
    a.download = `${title.trim() || 'meme'}.png`
    a.click()
  }

  const deleteMeme = async (id) => {
    await fetch(`/api/memes/${id}`, { method: 'DELETE' })
    refreshGallery()
  }

  const copyMeme = async (m) => {
    try {
      const blob = await fetch(m.image_url).then((r) => r.blob())
      await navigator.clipboard.write([
        new ClipboardItem({ 'image/png': blob }),
      ])
      setCopiedId(m.id)
      setTimeout(() => setCopiedId(null), 1500)
    } catch {
      flash('Copy failed — your browser may not allow image clipboard access')
    }
  }

  return (
    <div className="app">
      <header>
        <h1>
          Meme Maker <span className="v2">v2</span>{' '}
          <em className="project-tag">reimagined UVA CS 2110 Class Project</em>
        </h1>
        <p className="tagline">
          Paste (Ctrl+V), drop, or upload a picture — caption it — save it.
        </p>
      </header>

      <main>
        <section className="editor">
          {image ? (
            <div className="canvas-wrap">
              <canvas ref={canvasRef} />
            </div>
          ) : (
            <div
              className="dropzone"
              onClick={() => fileInputRef.current.click()}
              onDragOver={(e) => e.preventDefault()}
              onDrop={(e) => {
                e.preventDefault()
                loadFile(e.dataTransfer.files[0])
              }}
            >
              <span className="dropzone-icon">🖼️</span>
              <p>
                <strong>Paste an image</strong> (Ctrl+V), drag one here, or
                click to upload
              </p>
            </div>
          )}
          <input
            ref={fileInputRef}
            type="file"
            accept="image/*"
            hidden
            onChange={(e) => {
              loadFile(e.target.files[0])
              e.target.value = ''
            }}
          />

          <div className="controls">
            <label>
              Title (for the gallery)
              <input
                value={title}
                onChange={(e) => setTitle(e.target.value)}
                placeholder="My masterpiece"
              />
            </label>
            <label>
              Top text
              <input
                value={topText}
                onChange={(e) => setTopText(e.target.value)}
                placeholder="WHEN YOU FINALLY"
              />
            </label>
            <label>
              Bottom text
              <input
                value={bottomText}
                onChange={(e) => setBottomText(e.target.value)}
                placeholder="FINISH THE PROJECT"
              />
            </label>
            <label>
              Text size
              <input
                type="range"
                min="0.5"
                max="1.6"
                step="0.05"
                value={textScale}
                onChange={(e) => setTextScale(Number(e.target.value))}
              />
            </label>
            <div className="buttons">
              <button className="primary" onClick={saveMeme} disabled={!image}>
                Save to gallery
              </button>
              <button onClick={downloadMeme} disabled={!image}>
                Download PNG
              </button>
              <button onClick={() => setImage(null)} disabled={!image}>
                New image
              </button>
            </div>
            {status && <p className="status">{status}</p>}
          </div>
        </section>

        <section className="gallery">
          <h2>Gallery</h2>
          {memes.length === 0 ? (
            <p className="empty">No memes saved yet. Make one!</p>
          ) : (
            <div className="grid">
              {memes.map((m) => (
                <figure key={m.id} className="card">
                  <img src={m.image_url} alt={m.title} loading="lazy" />
                  <figcaption>
                    <span>{m.title}</span>
                    <div className="card-actions">
                      <button
                        className="copy"
                        title="Copy to clipboard"
                        onClick={() => copyMeme(m)}
                      >
                        {copiedId === m.id ? '✓' : '📋'}
                      </button>
                      <button
                        className="delete"
                        title="Delete"
                        onClick={() => deleteMeme(m.id)}
                      >
                        ✕
                      </button>
                    </div>
                  </figcaption>
                </figure>
              ))}
            </div>
          )}
        </section>
      </main>
    </div>
  )
}

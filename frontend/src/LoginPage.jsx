import { useState } from 'react'

export default function LoginPage({ onSuccess }) {
  const [mode, setMode] = useState('login')
  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  const submit = async (e) => {
    e.preventDefault()
    setError('')
    setBusy(true)
    try {
      const res = await fetch(`/api/auth/${mode}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ username, password }),
      })
      const data = await res.json().catch(() => ({}))
      if (res.ok) {
        onSuccess(data)
      } else {
        setError(data.error || 'Something went wrong')
      }
    } catch {
      setError('Could not reach the backend — is Flask running?')
    } finally {
      setBusy(false)
    }
  }

  return (
    <div className="login-page">
      <a className="back-link" href="#/">
        ← Back to Meme Maker
      </a>
      <form className="login-card" onSubmit={submit}>
        <h1>{mode === 'login' ? 'Welcome back' : 'Create your account'}</h1>
        <p className="login-sub">
          {mode === 'login'
            ? 'Sign in to your permanent gallery. Any memes you made as a guest come with you.'
            : 'Keep your memes forever. Your current guest gallery comes with you.'}
        </p>
        <label>
          Username
          <input
            value={username}
            onChange={(e) => setUsername(e.target.value)}
            autoComplete="username"
            autoFocus
            required
          />
        </label>
        <label>
          Password
          <input
            type="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            placeholder={mode === 'register' ? '8+ characters' : undefined}
            autoComplete={
              mode === 'login' ? 'current-password' : 'new-password'
            }
            required
          />
        </label>
        {error && <p className="auth-error">{error}</p>}
        <button className="primary" type="submit" disabled={busy}>
          {mode === 'login' ? 'Sign in' : 'Create account'}
        </button>
        <button
          type="button"
          className="linkish"
          onClick={() => {
            setMode(mode === 'login' ? 'register' : 'login')
            setError('')
          }}
        >
          {mode === 'login'
            ? 'New here? Create an account'
            : 'Have an account? Sign in'}
        </button>
      </form>
    </div>
  )
}

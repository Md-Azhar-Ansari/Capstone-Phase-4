import { useState, type FormEvent } from 'react'
import { Activity, Eye, EyeOff, LockKeyhole, UserRound } from 'lucide-react'
import './login.css'

type Props = { onLogin: (username: string, password: string) => Promise<void> }

export default function LoginPage({ onLogin }: Props) {
  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')
  const [showPassword, setShowPassword] = useState(false)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    if (loading) return
    setError('')
    setLoading(true)
    try {
      await onLogin(username.trim(), password)
    } catch (failure) {
      setError(failure instanceof Error ? failure.message : 'Unable to sign in. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <main className="login-page">
      <section className="login-card" aria-labelledby="login-title">
        <div className="login-brand">
          <span className="login-mark"><Activity size={22} aria-hidden="true" /></span>
          <span><strong>NetPulse</strong><small>NETWORK OPERATIONS</small></span>
        </div>
        <div className="login-intro">
          <div className="login-eyebrow">SECURE WORKSPACE</div>
          <h1 id="login-title">Welcome back</h1>
          <p>Sign in to view your device inventory and alerts.</p>
        </div>
        <form className="login-form" onSubmit={handleSubmit}>
          <label htmlFor="login-username">Username</label>
          <div className="login-input-wrap">
            <UserRound size={17} aria-hidden="true" />
            <input id="login-username" name="username" autoComplete="username" value={username} onChange={(event) => setUsername(event.target.value)} required autoFocus />
          </div>
          <label htmlFor="login-password">Password</label>
          <div className="login-input-wrap">
            <LockKeyhole size={17} aria-hidden="true" />
            <input id="login-password" name="password" type={showPassword ? 'text' : 'password'} autoComplete="current-password" value={password} onChange={(event) => setPassword(event.target.value)} required />
            <button className="password-toggle" type="button" onClick={() => setShowPassword((visible) => !visible)} aria-label={showPassword ? 'Hide password' : 'Show password'}>
              {showPassword ? <EyeOff size={17} /> : <Eye size={17} />}
            </button>
          </div>
          {error && <div className="login-error" role="alert">{error}</div>}
          <button className="login-submit" type="submit" disabled={loading}>
            {loading ? 'Signing in…' : 'Sign in'}
          </button>
        </form>
        <p className="login-footnote">Access is managed by your NetPulse administrator.</p>
      </section>
      <div className="login-ambient" aria-hidden="true"><span /><span /><span /></div>
    </main>
  )
}

import { useEffect, useState } from 'react'
import { BrowserRouter, Link, Navigate, Route, Routes, useNavigate } from 'react-router-dom'
import { client } from './api/client.js'
import { Dashboard, Directory, StudentForm, StudentDetail } from './pages/students.jsx'
import { Courses, CourseForm, CourseDetail, Entry } from './pages/courses.jsx'
import { Portal } from './pages/portal.jsx'

function AppShell() {
  const [user, setUser] = useState(null)
  const [loading, setLoading] = useState(Boolean(localStorage.getItem('sms_token')))
  const [message, setMessage] = useState('')
  const navigate = useNavigate()
  useEffect(() => {
    if (localStorage.getItem('sms_token')) client.get('/auth/me').then(({ data }) => setUser(data.data)).catch(() => {}).finally(() => setLoading(false))
    const expired = () => { setUser(null); setMessage('Session expired, please log in again'); navigate('/login', { replace: true }) }
    window.addEventListener('sms-session-expired', expired)
    return () => window.removeEventListener('sms-session-expired', expired)
  }, [navigate])
  function logout() { localStorage.removeItem('sms_token'); setUser(null); navigate('/login', { replace: true }) }
  if (loading) return <main className="center">Restoring your session…</main>
  const home = user?.role === 'admin' ? '/dashboard' : '/me'
  const guard = (role, component) => !user ? <Navigate to="/login" replace /> : user.role !== role ? <Navigate to={home} replace /> : component
  return <div className="app">
    {user && <header className="topbar"><Link className="brand" to={home}><span className="brand-icon">S</span><span>Student<span className="brand-light">Office</span></span></Link><nav aria-label="Main navigation">{user.role === 'admin' ? <><Link to="/dashboard">Overview</Link><Link to="/students">Students</Link><Link to="/courses">Courses</Link><Link to="/attendance">Attendance</Link><Link to="/marks">Marks</Link></> : <><Link to="/me">Profile</Link><Link to="/me/courses">Courses</Link><Link to="/me/attendance">Attendance</Link><Link to="/me/marks">Marks</Link></>}</nav><div className="account"><span>{user.name}</span><Link to="/change-password">Password</Link><button className="link-button" onClick={logout}>Log out</button></div></header>}
    <main className={user ? 'content' : 'login-wrap'}><Routes>
      <Route path="/login" element={user ? <Navigate to={home} replace /> : <Login message={message} onLogin={(u) => { setUser(u); setMessage(''); navigate(u.role === 'admin' ? '/dashboard' : '/me', { replace: true }) }} />} />
      <Route path="/" element={<Navigate to={user ? home : '/login'} replace />} />
      <Route path="/dashboard" element={guard('admin', <Dashboard />)} />
      <Route path="/students" element={guard('admin', <Directory />)} />
      <Route path="/students/new" element={guard('admin', <StudentForm />)} />
      <Route path="/students/:id" element={guard('admin', <StudentDetail />)} />
      <Route path="/students/:id/edit" element={guard('admin', <StudentForm />)} />
      <Route path="/courses" element={guard('admin', <Courses />)} />
      <Route path="/courses/new" element={guard('admin', <CourseForm />)} />
      <Route path="/courses/:id" element={guard('admin', <CourseDetail />)} />
      <Route path="/courses/:id/edit" element={guard('admin', <CourseForm />)} />
      <Route path="/attendance" element={guard('admin', <Entry type="attendance" />)} />
      <Route path="/marks" element={guard('admin', <Entry type="marks" />)} />
      <Route path="/me" element={guard('student', <Portal section="profile" />)} />
      <Route path="/me/:section" element={guard('student', <Portal />)} />
      <Route path="/change-password" element={user ? <Password /> : <Navigate to="/login" replace />} />
      <Route path="*" element={<div className="panel"><h1>Page not found</h1><Link to={user ? home : '/login'}>Go home</Link></div>} />
    </Routes></main>
  </div>
}

function Login({ onLogin, message }) {
  const [email, setEmail] = useState(''), [password, setPassword] = useState(''), [error, setError] = useState(''), [busy, setBusy] = useState(false)
  async function submit(event) { event.preventDefault(); setBusy(true); setError(''); try { const { data } = await client.post('/auth/login', { email, password }); localStorage.setItem('sms_token', data.data.access_token); onLogin(data.data.user) } catch (e) { setError(e.response?.data?.error?.message || 'Unable to sign in. Please try again.') } finally { setBusy(false) } }
  return <div className="login-card"><div className="brand login-brand"><span className="brand-icon">S</span> Student<span className="brand-light">Office</span></div><p className="eyebrow">WELCOME BACK</p><h1>Sign in to your workspace</h1><p className="muted">Your college records, all in one place.</p>{(message || error) && <p className="notice error" role="alert">{error || message}</p>}<form onSubmit={submit}><label>Email address<input type="email" required value={email} onChange={e => setEmail(e.target.value)} placeholder="you@college.edu" /></label><label>Password<input type="password" required value={password} onChange={e => setPassword(e.target.value)} placeholder="Enter your password" /></label><button disabled={busy}>{busy ? 'Signing in…' : 'Sign in'} <span>→</span></button></form><p className="login-note">A simpler way to manage student records.</p></div>
}

function Password() {
  const [values, setValues] = useState({ current_password: '', new_password: '' }), [message, setMessage] = useState(''), [busy, setBusy] = useState(false)
  async function submit(e) { e.preventDefault(); setBusy(true); try { await client.post('/auth/change-password', values); setMessage('Password updated'); setValues({ current_password: '', new_password: '' }) } catch (err) { setMessage(Object.values(err.response?.data?.error?.details || {})[0] || 'Unable to update password') } finally { setBusy(false) } }
  return <div className="narrow"><p className="eyebrow">ACCOUNT SETTINGS</p><h1>Change password</h1><div className="panel"><form onSubmit={submit}><label>Current password<input type="password" required value={values.current_password} onChange={e => setValues({ ...values, current_password: e.target.value })} /></label><label>New password<input type="password" required minLength="8" value={values.new_password} onChange={e => setValues({ ...values, new_password: e.target.value })} /></label>{message && <p role="status">{message}</p>}<button disabled={busy}>Update password</button></form></div></div>
}

export default function App() { return <BrowserRouter><AppShell /></BrowserRouter> }

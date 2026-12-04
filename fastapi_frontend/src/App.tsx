import Dashboard from './Dashboard'
import LoginPage from './LoginPage'
import { useAuth } from './useAuth'

export default function App() {
  const { user, signIn, signOut } = useAuth()
  return user
    ? <Dashboard user={user} onLogout={signOut} />
    : <LoginPage onLogin={signIn} />
}

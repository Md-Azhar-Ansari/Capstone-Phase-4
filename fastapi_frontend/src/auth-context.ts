import { createContext } from 'react'
import type { AuthUser } from './api'

export type AuthContextValue = {
  user: AuthUser | null
  signIn: (username: string, password: string) => Promise<void>
  signOut: () => void
}

export const AuthContext = createContext<AuthContextValue | null>(null)

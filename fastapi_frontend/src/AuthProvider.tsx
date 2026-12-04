import { useCallback, useEffect, useState, type ReactNode } from 'react'
import { getCurrentUser, login, setAccessToken, setUnauthorizedHandler } from './api'
import { AuthContext, type AuthContextValue } from './auth-context'

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<AuthContextValue['user']>(null)

  const signOut = useCallback(() => {
    setAccessToken(null)
    setUser(null)
  }, [])

  useEffect(() => {
    setUnauthorizedHandler(signOut)
    return () => setUnauthorizedHandler(() => undefined)
  }, [signOut])

  const signIn = useCallback(async (username: string, password: string) => {
    const token = await login(username, password)
    setAccessToken(token)
    try {
      const profile = await getCurrentUser()
      setUser(profile)
    } catch (error) {
      setAccessToken(null)
      throw error
    }
  }, [])

  return <AuthContext.Provider value={{ user, signIn, signOut }}>{children}</AuthContext.Provider>
}

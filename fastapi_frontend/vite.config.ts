import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

// https://vite.dev/config/
export default defineConfig(({ command }) => ({
  base: command === 'build' ? './' : '/',
  devtools: {
    // Remove this `apply` property to enable devtools for build as well
    apply: 'serve' as const,
  },
  plugins: [react()],
  server: {
    proxy: {
      '/auth': 'http://127.0.0.1:8001',
      '/devices': 'http://127.0.0.1:8001',
      '/alerts': 'http://127.0.0.1:8001',
      '/health': 'http://127.0.0.1:8001',
    },
  },
}))

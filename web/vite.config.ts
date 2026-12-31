import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

// The browser only talks to this site; /api is passed on to FastAPI.
// This keeps the login cookie on one site, so no CORS setup is needed.
const proxy = { '/api': 'http://127.0.0.1:8000' }

export default defineConfig({
  plugins: [react()],
  server: { proxy },
  preview: { proxy },
})

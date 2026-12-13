import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// All calls to /api/* are forwarded to the Flask server (server.py, port 5000).
// /api/rooms -> http://localhost:5000/rooms
export default defineConfig({
  plugins: [react()],
  server: {
    proxy: {
      '/api': {
        target: 'http://localhost:5000',
        changeOrigin: true,
        rewrite: (path) => path.replace(/^\/api/, ''),
      },
    },
  },
})

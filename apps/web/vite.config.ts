import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// The dev server listens on all interfaces (required in Docker).
export default defineConfig({
  plugins: [react()],
  server: {
    host: '0.0.0.0',
    port: 5173,
  },
})

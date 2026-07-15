import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// dev server proxies API calls to the Flask backend on :5000
export default defineConfig({
  plugins: [react()],
  server: {
    proxy: {
      '/api': 'http://localhost:5000',
    },
  },
})

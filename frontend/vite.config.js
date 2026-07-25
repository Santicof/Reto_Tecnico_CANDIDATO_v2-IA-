import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import { fileURLToPath } from 'url'
import path from 'path'

const __dirname = path.dirname(fileURLToPath(import.meta.url))

export default defineConfig({
  root: __dirname,
  plugins: [react()],
  server: {
    proxy: {
      '/analyze': 'http://127.0.0.1:8000',
      '/health':  'http://127.0.0.1:8000',
    }
  },
  build: {
    outDir: path.resolve(__dirname, '../api/static'),
    emptyOutDir: true,
  }
})

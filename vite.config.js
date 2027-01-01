import { fileURLToPath, URL } from 'node:url'

import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

// The browser only talks to this server, which passes API requests on to Django.
// Django compares the host with the page's address (CSRF check), so it must stay unchanged.
const django = { target: 'http://127.0.0.1:8000', changeOrigin: false }
const proxy = { '/api': django, '/media': django }

export default defineConfig({
  plugins: [vue()],
  server: {
    host: '127.0.0.1',
    port: 5173,
    strictPort: true,
    proxy,
    watch: { ignored: ['**/.venv/**', '**/book_django/**'] } // thousands of files that Vite does not need
  },
  preview: { host: '127.0.0.1', port: 4173, strictPort: true, proxy },
  resolve: {
    alias: {
      '@': fileURLToPath(new URL('./src', import.meta.url))
    }
  }
})

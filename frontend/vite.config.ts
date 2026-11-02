import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react()],
  server: {
    // Em desenvolvimento, o navegador chama /api/... e o Vite repassa ao backend
    // (FastAPI na porta 8001). Assim não há problema de CORS.
    proxy: {
      '/api': {
        target: 'http://localhost:8001',
        changeOrigin: true,
        rewrite: (caminho: string) => caminho.replace(/^\/api/, ''),
      },
    },
  },
})

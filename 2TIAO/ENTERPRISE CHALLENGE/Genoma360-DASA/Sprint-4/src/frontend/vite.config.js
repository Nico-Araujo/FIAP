import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
export default defineConfig({ plugins: [react()], server: { host: '127.0.0.1', proxy: { '/health': 'http://127.0.0.1:8000', '/relatorio': 'http://127.0.0.1:8000', '/resumo': 'http://127.0.0.1:8000', '/geneguide': 'http://127.0.0.1:8000' } } })

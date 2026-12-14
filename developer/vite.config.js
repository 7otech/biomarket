import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

export default defineConfig({
  plugins: [vue()],
  server: {
    port: 5195,
    strictPort: true,
    proxy: { '/api': { target: 'http://localhost:8030', changeOrigin: true } },
  },
})

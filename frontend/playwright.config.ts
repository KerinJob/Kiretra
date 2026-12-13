import { defineConfig } from '@playwright/test'

export default defineConfig({
  workers: 2,
  use: { channel: 'msedge', baseURL: 'http://127.0.0.1:8011' },
  webServer: {
    cwd: '../backend',
    command: '..\\.venv\\Scripts\\python.exe -m uvicorn main:app --host 127.0.0.1 --port 8011',
    url: 'http://127.0.0.1:8011/api/health',
    timeout: 90000,
  },
})

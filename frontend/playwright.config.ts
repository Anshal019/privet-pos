import { defineConfig } from "@playwright/test";
export default defineConfig({
  testDir: "./tests",
  workers: 1,
  use: { baseURL: "http://127.0.0.1:8877", headless: true, channel: "chrome" },
  webServer: {
    command: '"..\\.venv\\Scripts\\python.exe" tests/serve.py',
    url: "http://127.0.0.1:8877/health",
    reuseExistingServer: false,
    timeout: 30000,
  },
});

import { defineConfig, devices } from '@playwright/test';

const baseURL = process.env.PLAYWRIGHT_BASE_URL || 'http://127.0.0.1:5173';
const reuseExistingServer = !process.env.CI;
const backendCommand =
  process.env.PLAYWRIGHT_BACKEND_COMMAND ||
  (process.platform === 'win32'
    ? '..\\.venv\\Scripts\\python.exe ..\\monolith_fastapi\\run.py'
    : 'python ../monolith_fastapi/run.py');

export default defineConfig({
  testDir: './tests/e2e',
  fullyParallel: true,
  timeout: 45_000,
  expect: {
    timeout: 7_000,
  },
  retries: process.env.CI ? 2 : 0,
  reporter: process.env.CI ? 'github' : 'list',
  use: {
    baseURL,
    trace: 'on-first-retry',
    screenshot: 'only-on-failure',
    video: 'retain-on-failure',
  },
  webServer: [
    {
      command: backendCommand,
      url: process.env.VITE_MONOLITH_URL || 'http://127.0.0.1:5000/health',
      reuseExistingServer,
      timeout: 120_000,
      env: {
        ...process.env,
        APP_ENV: process.env.APP_ENV || 'development',
        ENVIRONMENT: process.env.ENVIRONMENT || 'development',
        JWT_SECRET_KEY:
          process.env.JWT_SECRET_KEY || 'dev-monolith-jwt-secret-change-this',
        JWT_SECRET:
          process.env.JWT_SECRET || process.env.JWT_SECRET_KEY || 'dev-monolith-jwt-secret-change-this',
        SECRET_KEY:
          process.env.SECRET_KEY || process.env.JWT_SECRET_KEY || 'dev-monolith-jwt-secret-change-this',
        DATABASE_URL:
          process.env.DATABASE_URL ||
          'sqlite:///C:/Users/manue/OneDrive/Documentos/Code/e-commerce/e-commerce/.runtime/data/playwright_web.db',
        MONOLITH_STRICT_STARTUP: process.env.MONOLITH_STRICT_STARTUP || 'false',
        MONOLITH_DEBUG: process.env.MONOLITH_DEBUG || 'false',
        MONOLITH_HOST: '127.0.0.1',
        MONOLITH_PORT: '5000',
      },
    },
    {
      command: 'pnpm build && pnpm preview --host 127.0.0.1 --port 5173',
      url: baseURL,
      reuseExistingServer,
      timeout: 120_000,
      env: {
        ...process.env,
        VITE_MONOLITH_URL: process.env.VITE_MONOLITH_URL || 'http://127.0.0.1:5000',
      },
    },
  ],
  projects: [
    {
      name: 'chromium',
      use: { ...devices['Desktop Chrome'] },
    },
    {
      name: 'mobile',
      use: { ...devices['Pixel 7'] },
    },
  ],
});

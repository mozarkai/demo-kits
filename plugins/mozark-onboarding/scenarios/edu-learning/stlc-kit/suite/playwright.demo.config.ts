import { defineConfig } from '@playwright/test';
import { defineBddConfig } from 'playwright-bdd';

// Feature files come from TCM AI Author test cases; steps live in ./steps.
const testDir = defineBddConfig({
  outputDir: '.features-gen-demo',
  features: 'demo/features/**/*.feature',
  steps: ['steps/**/*.ts', 'support/fixtures.ts'],
});

export default defineConfig({
  testDir,
  timeout: 120_000,
  expect: { timeout: 8_000 },
  fullyParallel: true,
  workers: process.env.CI ? 2 : 4,
  retries: 0,
  outputDir: 'demo/test-results',
  reporter: [
    ['list'],
    ['json', { outputFile: 'demo/reports/results.json' }],
    ['junit', { outputFile: 'demo/reports/junit.xml' }],
    ['html', { outputFolder: 'demo/reports/html', open: 'never' }],
  ],
  use: {
    baseURL: process.env.BASE_URL || 'https://testing.dev.mozark.ai',
    channel: 'chrome',
    viewport: { width: 1440, height: 900 },
    screenshot: 'on',
    video: 'retain-on-failure',
    trace: 'off',
    actionTimeout: 10_000,
  },
});

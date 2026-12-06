import { defineConfig } from 'vitest/config';

export default defineConfig({
  test: {
    environment: 'jsdom',
    include: ['src/**/*.test.ts', 'src/**/*.test.tsx'],
    coverage: {
      provider: 'v8',
      include: ['src/**/*.ts', 'src/**/*.tsx'],
      exclude: ['src/**/*.test.ts', 'src/**/*.test.tsx'],
      reporter: ['text-summary'],
      // Ratcheted to the measured baseline (96.96 / 86.2 / 100 / 100 on 2026-12-06), rounded down.
      thresholds: { statements: 96, branches: 86, functions: 100, lines: 100 },
    },
  },
});

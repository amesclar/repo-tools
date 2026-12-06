import { defineConfig } from 'vitest/config';

export default defineConfig({
  test: {
    include: ['src/**/*.test.ts'],
    coverage: {
      provider: 'v8',
      include: ['src/**/*.ts'],
      exclude: ['src/**/*.test.ts'],
      reporter: ['text-summary'],
      // The floor for a tool here: raise it with the code that earns it.
      thresholds: { statements: 90, branches: 90, functions: 90, lines: 90 },
    },
  },
});

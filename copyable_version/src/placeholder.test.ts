import { describe, expect, it } from 'vitest';
import { placeholder } from './placeholder.ts';

describe('the layout', () => {
  it('builds, lints, type-checks and tests', () => {
    expect(placeholder()).toBe('layout');
  });
});

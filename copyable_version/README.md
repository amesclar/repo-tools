# copyable_version

A version badge that copies what a bug report needs: the app and its version, the fields the app
contributes, the timezone and the browser. Ported from wind-map, where the badge and the feedback
ticket carry the same block (SCRUM-319, SCRUM-320), so a report can be pasted whole.

Tag: `copyable-version-v0.1.0`. Copy `copyable_version/src/` into the consuming app; see the
[repository README](../README.md) for the pin.

## What the app supplies

- React 19 (`react`, `react-dom`) and a browser with `navigator.clipboard`.
- The version string it displays: `VERSION` plus `-` plus the short commit hash, `0.0.0-a1b2c3d`
  before the first release (ai-rules' release rule). The badge never reads a version file itself.
- Optionally, its own fields, e.g. `{ map_zoom: 11 }`.

## Usage

```tsx
import { VersionBadge } from './vendor/copyable_version/VersionBadge.tsx';

<h1>
  Wind Map
  <VersionBadge appName="Wind Map" version={__APP_VERSION__} extra={{ map_zoom: zoom }} />
</h1>;
```

`extra` keeps its order and each key is labelled by its words, so `map_zoom` reads as `Map zoom`.

## What it copies

```text
Wind Map v0.18.0-db9f569
Map zoom: 11
Timezone: America/Los_Angeles
Browser: Mozilla/5.0 (Macintosh) AppleWebKit/537.36
```

A missing value says `unknown` rather than leaving a line that looks truncated, and the confirmation
(`v0.18.0-db9f569 copied to clipboard`, or `Could not copy the version`) clears itself after 2.5 s.

## Styles

The defaults are wind-map's Tailwind utility classes; pass `className` to replace them. The component
renders one `<button data-testid="app-version">` and, while it is showing, one
`<span role="status" data-testid="version-copy-status">`.

## This tool's own gate

```bash
npm install --no-audit --no-fund && npm run lint && npm run typecheck && npm run test:coverage
```

`web tools` in the repository's CI runs the same commands, so a copy that does not build here does not
land. There is no lockfile on purpose: the dependencies above are pinned exactly, and the directory is
copied into a consumer app whose own lockfile is the pin that matters — the shape `jira_agent` uses with
`requirements-dev.txt`.

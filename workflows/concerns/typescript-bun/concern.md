# Concern: TypeScript + Bun

## Category
tech-stack

## Areas
all

## Slot
language-runtime

## Components

- **TypeScript**: `strict`, `noUncheckedIndexedAccess`, `exactOptionalPropertyTypes`
- **Runtime / PM**: Bun 1.x (`bun install`/`add`, `bun.lock`, Bun workspaces in root `package.json`)
- **Lint / Format / Test**: Biome (tabs, width 100, `noUnusedImports: error`); `bun:test`
- **Config**: Single `zod` schema (`env.ts`) over merged JSON + `process.env` (no `dotenv`; Bun loads `.env` natively)

## Constraints

- Gates: `tsc --noEmit` (or `bun run typecheck`) and `bun run lint` (Biome).
- Use `bun run`, start via `bun src/index.ts`, lock with `bun.lock`, omit `engines.node`, and drop `tsx`/`ts-node` (native `.ts`).
- Use Bun-native APIs: `Bun.serve()`, `Bun.file()`, `Bun.spawn()`.
- Parse config once at startup in `env.ts` into a frozen typed object passed from the entrypoint; fail at startup on invalid/missing keys.
- Read `process.env` only inside `env.ts` — prefer `process.env` over `Bun.env` so Next.js on Node/Edge (where `Bun.env` is undefined) works too. Never log/serialize secrets (redact or omit).
- `twelve-factor` layering: `config/default.json` + `config/<env>.json` deep-merged under `process.env`. Avoid `.env.<env>`/`.env.local` (Bun auto-loads them — pass `--env-file` explicitly or none).

## Drift Signals

- `npm run` → `bun run`
- `prettier`/`eslint` → Biome
- `vitest`/`jest` → `bun:test`
- `tsx`/`ts-node` → remove
- `@hono/node-server` or `*-node-*` HTTP adapters → `Bun.serve()`
- `node dist/` start → `bun src/`
- `engines.node` or `package-lock.json`/`yarn.lock` → remove (`bun.lock`)
- `process.env.X`/`Bun.env.X` outside `env.ts` → typed config object

## When to use

TypeScript single-package or monorepo projects targeting Bun (not Node.js/npm/yarn/pnpm). Also defines target state and drift fixes for projects drifted toward Node tooling.

## Artifact Impact

- `TD`: strict tsconfig, Bun-native APIs, workspaces, Biome config, central `env.ts` + config-key contract (owner/source per key)

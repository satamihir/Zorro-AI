# Frontend setup

This project uses a Vite + React SPA because the frontend is an internal tool that mainly needs fast iteration, authenticated app flows, and a clean connection to the FastAPI backend. We do not need the extra server-rendering, SEO, or full-stack routing features that Next.js is optimized for.

## Init (from empty `frontend/`)

```bash
cd frontend
pnpm create vite . --template react-ts
pnpm install
pnpm add react-router-dom @supabase/supabase-js
pnpm add -D tailwindcss @tailwindcss/vite
```

Before running shadcn, wire up Tailwind and the `@/` import alias (`shadcn init` refuses to run without them):

1. `src/index.css`: replace the template styles with `@import "tailwindcss";`
2. `vite.config.ts`: add the `tailwindcss()` plugin from `@tailwindcss/vite`, and alias `@` to `./src` under `resolve.alias`.
3. `tsconfig.json` and `tsconfig.app.json`: add `"paths": { "@/*": ["./src/*"] }` under `compilerOptions`.

Then initialise shadcn (`-t vite` matters: `--defaults` assumes a Next.js project):

```bash
pnpm dlx shadcn@latest init -t vite -b base -p nova -y --no-monorepo --no-rtl
```

This writes `components.json`, `src/lib/utils.ts`, `src/components/ui/button.tsx`, and the theme in `src/index.css`. shadcn components export helpers such as `buttonVariants`, so `eslint.config.js` turns off `react-refresh/only-export-components` for `src/components/ui/`.

All installs respect the 7-day minimum release age in `pnpm-workspace.yaml`. If a template asks for a version newer than that, lower the range in `package.json` rather than turning the rule off.

## Run

```bash
cd frontend
pnpm install
pnpm dev
```

## Check

```bash
pnpm tsc --noEmit
pnpm lint
```

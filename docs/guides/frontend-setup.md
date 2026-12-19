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

## Chat flow

![Frontend chat flow](../diagrams/frontend-chat-flow.svg)

The thread id in the URL is the source of truth, so reload, back button and shared links behave the same. `ChatPanel` is the only place the AI SDK's `useChat` runs; thread list and history go through the existing `api` client.

Open or reload a thread:

1. URL is `/chat/:threadId` → `ChatThread` reads the id.
2. `GET /threads/{id}/messages` (skeleton while loading; `404` → "Thread not found").
3. Render `<ChatPanel key={threadId}>` with the stored messages as `useChat`'s starting messages. A new key on thread switch remounts the panel, so nothing stale carries over.

Start a new chat:

1. Click New chat (sidebar or `/chat` empty state) → `POST /threads`.
2. `refreshThreads()` so it shows in the sidebar, then `navigate('/chat/:id')`.

Send a message:

1. `ChatInput` calls `sendMessage({ text })` → status `submitted`: input disabled, "Thinking…" and Stop shown.
2. `chatTransport` fetches the Supabase token and posts `{ id: threadId, messages }` to `POST /chat/stream`.
3. Text deltas arrive → status `streaming`; the reply grows in `MessageList`, which auto-scrolls.
4. `finish` → status `ready`; `onFinish` calls `refreshThreads()` so the sidebar picks up the new title and order.
5. On failure → status `error`: inline banner with Retry (`regenerate()`). Stop calls `stop()`.

`useChat` gets `generateId: () => crypto.randomUUID()`: the backend keeps UUID message ids, which lets a regenerate replace the stored reply instead of saving the question twice.

Files: `lib/api.ts` (thread calls + types), `lib/chatTransport.ts`, `pages/chat/{ChatLayout,ChatIndex,ChatThread}.tsx`, `components/chat/{ThreadSidebar,ChatPanel,MessageList,MessageBubble,ChatInput,StreamingIndicator}.tsx`. `pages/Home.tsx` (the `/me` check) is deleted. New deps: `ai`, `@ai-sdk/react`; shadcn `textarea`, `scroll-area`, `skeleton`.

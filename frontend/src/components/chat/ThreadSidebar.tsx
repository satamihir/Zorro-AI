import { LogOut, PanelLeftClose, PanelLeftOpen, Plus } from 'lucide-react'
import { NavLink } from 'react-router-dom'

import { Button } from '@/components/ui/button'
import { Skeleton } from '@/components/ui/skeleton'
import type { Thread } from '@/lib/api'

type ThreadSidebarProps = {
  threads: Thread[] | null
  error: string | null
  isCreatingThread: boolean
  isCollapsed: boolean
  onToggleCollapsed: () => void
  onNewChat: () => void
  onSignOut: () => void
}

export function ThreadSidebar({
  threads,
  error,
  isCreatingThread,
  isCollapsed,
  onToggleCollapsed,
  onNewChat,
  onSignOut,
}: ThreadSidebarProps) {
  if (isCollapsed) {
    return (
      <aside className="flex h-full flex-col items-center gap-2 bg-sidebar py-3 text-sidebar-foreground">
        <Button variant="ghost" size="icon" onClick={onToggleCollapsed} aria-label="Expand sidebar" title="Expand sidebar">
          <PanelLeftOpen />
        </Button>
        <Button
          size="icon"
          onClick={onNewChat}
          disabled={isCreatingThread}
          aria-label="New chat"
          title="New chat"
        >
          <Plus />
        </Button>
        <div className="flex-1" />
        <Button variant="ghost" size="icon" onClick={onSignOut} aria-label="Sign out" title="Sign out">
          <LogOut />
        </Button>
      </aside>
    )
  }

  return (
    <aside className="flex h-full flex-col bg-sidebar text-sidebar-foreground">
      <div className="flex items-center justify-between gap-2 px-3 pt-3">
        <span className="truncate text-base font-semibold">Zorro AI Copilot</span>
        <Button variant="ghost" size="icon" onClick={onToggleCollapsed} aria-label="Collapse sidebar" title="Collapse sidebar">
          <PanelLeftClose />
        </Button>
      </div>

      <div className="p-3">
        <Button className="w-full" onClick={onNewChat} disabled={isCreatingThread}>
          <Plus />
          {isCreatingThread ? 'Creating…' : 'New chat'}
        </Button>
      </div>

      <nav aria-label="Chats" className="min-h-0 flex-1 overflow-y-auto px-3 pb-3">
        {error ? (
          <p className="px-2 py-1 text-sm text-destructive" role="alert">
            {error}
          </p>
        ) : null}

        {threads === null && !error ? (
          <div className="space-y-2 px-2 py-1">
            <Skeleton className="h-4 w-4/5" />
            <Skeleton className="h-4 w-3/5" />
            <Skeleton className="h-4 w-2/3" />
          </div>
        ) : null}

        {threads?.length === 0 ? (
          <p className="px-2 py-1 text-sm text-muted-foreground">No chats yet.</p>
        ) : null}

        <ul className="space-y-0.5">
          {threads?.map((thread) => (
            <li key={thread.id}>
              <NavLink
                to={`/chat/${thread.id}`}
                title={thread.title}
                className={({ isActive }) =>
                  `block truncate rounded-md px-2 py-1.5 text-sm transition-colors hover:bg-sidebar-accent ${
                    isActive ? 'bg-sidebar-accent font-medium text-sidebar-accent-foreground' : ''
                  }`
                }
              >
                {thread.title}
              </NavLink>
            </li>
          ))}
        </ul>
      </nav>

      <div className="border-t p-3">
        <Button variant="ghost" className="w-full justify-start" onClick={onSignOut}>
          <LogOut />
          Sign out
        </Button>
      </div>
    </aside>
  )
}

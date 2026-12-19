import { useCallback, useEffect, useState } from 'react'
import { Outlet, useNavigate } from 'react-router-dom'
import { useDefaultLayout, usePanelRef } from 'react-resizable-panels'

import { ThreadSidebar } from '@/components/chat/ThreadSidebar'
import { ResizableHandle, ResizablePanel, ResizablePanelGroup } from '@/components/ui/resizable'
import type { ChatLayoutContext } from '@/hooks/useChatLayout'
import { createThread, listThreads, type Thread } from '@/lib/api'
import { describeError } from '@/lib/http'
import { supabase } from '@/lib/supabase'

// Sidebar sizes in pixels. Dragging below the minimum snaps it to the icon rail.
const SIDEBAR_COLLAPSED_PX = 56
const SIDEBAR_DEFAULT_PX = 256
const SIDEBAR_MIN_PX = 200
const SIDEBAR_MAX_PX = 480

export function ChatLayout() {
  const navigate = useNavigate()
  const [threads, setThreads] = useState<Thread[] | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [isCreatingThread, setIsCreatingThread] = useState(false)
  const [isSidebarCollapsed, setIsSidebarCollapsed] = useState(false)
  const sidebarRef = usePanelRef()
  // Saves the sidebar width (and collapsed state) to localStorage.
  const savedLayout = useDefaultLayout({ id: 'zorro.chatLayout' })

  const refreshThreads = useCallback(async () => {
    try {
      setThreads(await listThreads())
      setError(null)
    } catch (err) {
      setError(describeError(err, 'Could not load your chats.'))
    }
  }, [])

  useEffect(() => {
    let active = true
    listThreads()
      .then((loaded) => {
        if (active) setThreads(loaded)
      })
      .catch((err: unknown) => {
        if (active) setError(describeError(err, 'Could not load your chats.'))
      })
    return () => {
      active = false
    }
  }, [])

  const startNewChat = useCallback(async () => {
    setIsCreatingThread(true)
    try {
      const thread = await createThread()
      setThreads((current) => [thread, ...(current ?? [])])
      setError(null)
      navigate(`/chat/${thread.id}`)
    } catch (err) {
      setError(describeError(err, 'Could not start a new chat.'))
    } finally {
      setIsCreatingThread(false)
    }
  }, [navigate])

  async function handleSignOut() {
    await supabase.auth.signOut()
    navigate('/login', { replace: true })
  }

  const context: ChatLayoutContext = { refreshThreads, startNewChat, isCreatingThread }

  return (
    // The panel group sets an inline `height: 100%`, so the viewport height goes on a wrapper.
    <div className="h-dvh bg-background text-foreground">
      <ResizablePanelGroup
        id="zorro.chatLayout"
        defaultLayout={savedLayout.defaultLayout}
        onLayoutChange={savedLayout.onLayoutChange}
        onLayoutChanged={savedLayout.onLayoutChanged}
      >
        <ResizablePanel
          id="sidebar"
          panelRef={sidebarRef}
          defaultSize={SIDEBAR_DEFAULT_PX}
          minSize={SIDEBAR_MIN_PX}
          maxSize={SIDEBAR_MAX_PX}
          collapsible
          collapsedSize={SIDEBAR_COLLAPSED_PX}
          onResize={(size) => setIsSidebarCollapsed(size.inPixels <= SIDEBAR_COLLAPSED_PX + 1)}
        >
          <ThreadSidebar
            threads={threads}
            error={error}
            isCreatingThread={isCreatingThread}
            isCollapsed={isSidebarCollapsed}
            onToggleCollapsed={() =>
              isSidebarCollapsed ? sidebarRef.current?.expand() : sidebarRef.current?.collapse()
            }
            onNewChat={() => void startNewChat()}
            onSignOut={() => void handleSignOut()}
          />
        </ResizablePanel>
        <ResizableHandle withHandle aria-label="Resize sidebar" />
        <ResizablePanel id="main" minSize="50%">
          <main className="flex h-full min-w-0 flex-col">
            <Outlet context={context} />
          </main>
        </ResizablePanel>
      </ResizablePanelGroup>
    </div>
  )
}

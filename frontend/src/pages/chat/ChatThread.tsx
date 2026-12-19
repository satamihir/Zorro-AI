import { useEffect, useState } from 'react'
import type { UIMessage } from 'ai'
import { Link, Navigate, useParams } from 'react-router-dom'

import { ChatPanel } from '@/components/chat/ChatPanel'
import { Skeleton } from '@/components/ui/skeleton'
import { getThreadMessages } from '@/lib/api'
import { describeError } from '@/lib/http'

// Results are tagged with their thread id so a slow response for the previous
// thread is never shown under the current one.
type Loaded =
  | { threadId: string; messages: UIMessage[]; error: null }
  | { threadId: string; messages: null; error: string }

export function ChatThread() {
  const { threadId } = useParams()
  const [loaded, setLoaded] = useState<Loaded | null>(null)

  useEffect(() => {
    if (!threadId) {
      return
    }
    let active = true
    getThreadMessages(threadId)
      .then((messages) => {
        if (active) setLoaded({ threadId, messages, error: null })
      })
      .catch((err: unknown) => {
        if (active) {
          setLoaded({ threadId, messages: null, error: describeError(err, 'Could not load this chat.') })
        }
      })
    return () => {
      active = false
    }
  }, [threadId])

  if (!threadId) {
    return <Navigate to="/chat" replace />
  }

  if (loaded?.threadId !== threadId) {
    return (
      <div className="mx-auto w-full max-w-3xl space-y-4 p-6" aria-busy="true">
        <Skeleton className="ml-auto h-9 w-2/5" />
        <Skeleton className="h-16 w-3/4" />
        <Skeleton className="ml-auto h-9 w-1/3" />
      </div>
    )
  }

  if (loaded.error !== null) {
    return (
      <div className="flex flex-1 flex-col items-center justify-center gap-2 p-6 text-center">
        <p className="text-sm text-destructive" role="alert">
          {loaded.error}
        </p>
        <Link to="/chat" className="text-sm underline underline-offset-4">
          Back to chats
        </Link>
      </div>
    )
  }

  // A new key on thread switch remounts the panel, so no chat state carries over.
  return <ChatPanel key={threadId} threadId={threadId} initialMessages={loaded.messages} />
}

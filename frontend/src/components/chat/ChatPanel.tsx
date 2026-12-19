import { useChat } from '@ai-sdk/react'
import type { UIMessage } from 'ai'

import { ChatInput } from '@/components/chat/ChatInput'
import { MessageList } from '@/components/chat/MessageList'
import { Button } from '@/components/ui/button'
import { useChatLayout } from '@/hooks/useChatLayout'
import { chatTransport, describeChatError } from '@/lib/chatTransport'

type ChatPanelProps = {
  threadId: string
  initialMessages: UIMessage[]
}

export function ChatPanel({ threadId, initialMessages }: ChatPanelProps) {
  const { refreshThreads } = useChatLayout()
  const { messages, sendMessage, regenerate, stop, status, error } = useChat({
    id: threadId,
    messages: initialMessages,
    transport: chatTransport,
    // UUIDs let the backend keep our message id, which is how a retry finds the stored question.
    generateId: () => crypto.randomUUID(),
    // Picks up the auto-title and the new sort order in the sidebar.
    onFinish: () => void refreshThreads(),
  })

  const isBusy = status === 'submitted' || status === 'streaming'

  return (
    <div className="flex min-h-0 flex-1 flex-col">
      <MessageList messages={messages} status={status} />

      <div className="mx-auto w-full max-w-3xl px-4 pb-4">
        {error ? (
          <div
            className="mb-2 flex items-center justify-between gap-3 rounded-lg border border-destructive/30 bg-destructive/5 px-3 py-2 text-sm text-destructive"
            role="alert"
          >
            <span>{describeChatError(error)}</span>
            <Button variant="outline" size="sm" onClick={() => void regenerate()}>
              Retry
            </Button>
          </div>
        ) : null}

        <ChatInput
          isBusy={isBusy}
          onSend={(text) => void sendMessage({ text })}
          onStop={() => void stop()}
        />
      </div>
    </div>
  )
}

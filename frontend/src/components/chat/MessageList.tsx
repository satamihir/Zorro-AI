import { useEffect, useRef } from 'react'
import type { ChatStatus, UIMessage } from 'ai'

import { MessageBubble } from '@/components/chat/MessageBubble'
import { StreamingIndicator } from '@/components/chat/StreamingIndicator'

type MessageListProps = {
  messages: UIMessage[]
  status: ChatStatus
}

export function MessageList({ messages, status }: MessageListProps) {
  const scrollRef = useRef<HTMLDivElement>(null)

  // Follow the reply as it streams in.
  useEffect(() => {
    const element = scrollRef.current
    if (element) {
      element.scrollTop = element.scrollHeight
    }
  }, [messages, status])

  return (
    <div ref={scrollRef} className="min-h-0 flex-1 overflow-y-auto">
      <div className="mx-auto flex w-full max-w-3xl flex-col gap-4 px-4 py-6">
        {messages.length === 0 ? (
          <p className="py-12 text-center text-sm text-muted-foreground">
            Ask a question about the filings to start.
          </p>
        ) : null}

        {messages.map((message) => (
          <MessageBubble key={message.id} message={message} />
        ))}

        {status === 'submitted' ? <StreamingIndicator /> : null}
      </div>
    </div>
  )
}

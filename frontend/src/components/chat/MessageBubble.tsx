import type { UIMessage } from 'ai'

type MessageBubbleProps = {
  message: UIMessage
}

// Only text parts are shown for now; citation parts arrive in Phase 7.
function messageText(message: UIMessage): string {
  return message.parts
    .map((part) => (part.type === 'text' ? part.text : ''))
    .join('')
}

export function MessageBubble({ message }: MessageBubbleProps) {
  const text = messageText(message)
  if (!text) {
    return null
  }

  if (message.role === 'user') {
    return (
      <div className="ml-auto max-w-[80%] rounded-2xl bg-primary px-4 py-2 whitespace-pre-wrap text-primary-foreground">
        {text}
      </div>
    )
  }

  return <div className="max-w-[90%] leading-relaxed whitespace-pre-wrap">{text}</div>
}

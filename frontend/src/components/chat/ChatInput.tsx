import { useState, type FormEvent, type KeyboardEvent } from 'react'
import { ArrowUp, Square } from 'lucide-react'

import { Button } from '@/components/ui/button'
import { Textarea } from '@/components/ui/textarea'

type ChatInputProps = {
  isBusy: boolean
  onSend: (text: string) => void
  onStop: () => void
}

export function ChatInput({ isBusy, onSend, onStop }: ChatInputProps) {
  const [text, setText] = useState('')
  const canSend = !isBusy && text.trim() !== ''

  function submit() {
    if (!canSend) {
      return
    }
    onSend(text.trim())
    setText('')
  }

  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    submit()
  }

  // Enter sends, Shift+Enter adds a line; ignore Enter while an IME is composing.
  function handleKeyDown(event: KeyboardEvent<HTMLTextAreaElement>) {
    if (event.key === 'Enter' && !event.shiftKey && !event.nativeEvent.isComposing) {
      event.preventDefault()
      submit()
    }
  }

  return (
    <form
      onSubmit={handleSubmit}
      className="flex items-end gap-2 rounded-xl border bg-background p-2 focus-within:ring-3 focus-within:ring-ring/50"
    >
      <label htmlFor="chat-input" className="sr-only">
        Message
      </label>
      <Textarea
        id="chat-input"
        name="message"
        rows={1}
        value={text}
        onChange={(event) => setText(event.target.value)}
        onKeyDown={handleKeyDown}
        placeholder="Ask a question…"
        className="max-h-40 min-h-9 resize-none border-0 shadow-none focus-visible:ring-0 dark:bg-transparent"
      />
      {isBusy ? (
        <Button type="button" size="icon" variant="outline" onClick={onStop} aria-label="Stop">
          <Square />
        </Button>
      ) : (
        <Button type="submit" size="icon" disabled={!canSend} aria-label="Send">
          <ArrowUp />
        </Button>
      )}
    </form>
  )
}

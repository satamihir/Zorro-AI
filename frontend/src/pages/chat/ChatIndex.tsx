import { Plus } from 'lucide-react'

import { Button } from '@/components/ui/button'
import { useChatLayout } from '@/hooks/useChatLayout'

export function ChatIndex() {
  const { startNewChat, isCreatingThread } = useChatLayout()

  return (
    <div className="flex flex-1 flex-col items-center justify-center gap-3 p-6 text-center">
      <h1 className="text-2xl font-medium">Start a conversation</h1>
      <p className="max-w-md text-sm text-muted-foreground">
        Choose an existing thread from the sidebar or create a new chat to ask questions about SEC
        filings.
      </p>
      <Button className="mt-2" onClick={() => void startNewChat()} disabled={isCreatingThread}>
        <Plus />
        {isCreatingThread ? 'Creating…' : 'New chat'}
      </Button>
    </div>
  )
}

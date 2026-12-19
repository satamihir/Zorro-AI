import { useOutletContext } from 'react-router-dom'

export type ChatLayoutContext = {
  refreshThreads: () => Promise<void>
  startNewChat: () => Promise<void>
  isCreatingThread: boolean
}

/** What `ChatLayout` shares with the routed chat pages through `<Outlet context>`. */
export function useChatLayout(): ChatLayoutContext {
  return useOutletContext<ChatLayoutContext>()
}

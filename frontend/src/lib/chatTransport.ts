import { APICallError, DefaultChatTransport, type UIMessage } from 'ai'

import { getAccessToken } from '@/lib/api'
import { env } from '@/lib/env'

// The default request body is `{ id, messages, trigger, messageId }`; the backend
// reads `id` as the thread id because each chat is created with `id: threadId`.
export const chatTransport = new DefaultChatTransport<UIMessage>({
  api: `${env.apiBaseUrl}/chat/stream`,
  headers: async (): Promise<Record<string, string>> => {
    const token = await getAccessToken()
    return token ? { Authorization: `Bearer ${token}` } : {}
  },
})

/** A message fit to show the user for an error raised while sending or streaming. */
export function describeChatError(error: Error): string {
  if (error instanceof TypeError) {
    return 'Could not reach the server. Check your connection and try again.'
  }
  if (APICallError.isInstance(error)) {
    if (error.statusCode === 401) {
      return 'Your session has expired. Sign in again.'
    }
    return detailFrom(error.responseBody) ?? 'The request failed. Please try again.'
  }
  // Errors sent inside the stream (e.g. "The reply could not be saved") are already worded for the user.
  return error.message || 'Something went wrong. Please try again.'
}

function detailFrom(body: string | undefined): string | null {
  if (!body) {
    return null
  }
  try {
    const parsed: unknown = JSON.parse(body)
    if (
      parsed !== null &&
      typeof parsed === 'object' &&
      'detail' in parsed &&
      typeof parsed.detail === 'string'
    ) {
      return parsed.detail
    }
  } catch {
    // Not JSON: fall through to the generic message.
  }
  return null
}

import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { createPinia, setActivePinia } from 'pinia'
import * as api from '@/services/Social/messages'
import { POLL_INTERVAL_MS, useMessagesStore } from '../messagesStore'

vi.mock('@/services/Social/messages', () => ({
  listConversations: vi.fn(),
  startConversation: vi.fn(),
  getConversation: vi.fn(),
  listMessages: vi.fn(),
  sendMessage: vi.fn(),
  markConversationRead: vi.fn(),
  getUnreadSummary: vi.fn(),
  listBlocks: vi.fn(),
  blockUser: vi.fn(),
  unblockUser: vi.fn(),
}))

const msg = (id, mine = false, content = `m${id}`) => ({
  id,
  content,
  is_mine: mine,
  created_at: '2026-12-03T10:00:00Z',
})
const conv = (id = 'c1', unread = 0) => ({
  id,
  other_user: { id: 'u2', full_name: 'Bob' },
  unread_count: unread,
  last_message: null,
})

describe('messages store', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
    vi.clearAllMocks()
    api.listConversations.mockResolvedValue([conv('c1', 2)])
    api.getUnreadSummary.mockResolvedValue({ unread_messages: 2, unread_conversations: 1 })
    api.listMessages.mockResolvedValue({ results: [msg(1), msg(2)], has_more: false })
    api.markConversationRead.mockResolvedValue({ last_read_message_id: 2 })
  })
  afterEach(() => vi.useRealTimers())

  it('opens a conversation, loads its messages and marks incoming ones read', async () => {
    const store = useMessagesStore()
    await store.loadConversations()
    await store.openConversation('c1')
    expect(store.messages.map((m) => m.id)).toEqual([1, 2])
    expect(api.markConversationRead).toHaveBeenCalledWith('c1', 2)
    expect(store.conversations[0].unread_count).toBe(0)
  })

  it("does not call mark-read when every message is the user's own", async () => {
    api.listMessages.mockResolvedValue({ results: [msg(1, true)], has_more: false })
    const store = useMessagesStore()
    await store.openConversation('c1')
    expect(api.markConversationRead).not.toHaveBeenCalled()
  })

  it('send merges the new message once even if a poll returns it too', async () => {
    api.sendMessage.mockResolvedValue(msg(3, true))
    const store = useMessagesStore()
    await store.openConversation('c1')
    await store.send('hello')
    api.listMessages.mockResolvedValue({ results: [msg(3, true), msg(4)], has_more: false })
    await store.poll()
    expect(store.messages.map((m) => m.id)).toEqual([1, 2, 3, 4])
    expect(api.listMessages).toHaveBeenLastCalledWith('c1', { after: 3 })
  })

  it('send failures propagate and reset the sending flag', async () => {
    const failure = { response: { status: 403, data: { detail: "You can't message this user." } } }
    api.sendMessage.mockRejectedValue(failure)
    const store = useMessagesStore()
    await store.openConversation('c1')
    await expect(store.send('x')).rejects.toBe(failure)
    expect(store.sending).toBe(false)
    expect(store.messages).toHaveLength(2)
  })

  it('loads earlier history before the oldest message', async () => {
    const store = useMessagesStore()
    api.listMessages.mockResolvedValueOnce({ results: [msg(5), msg(6)], has_more: true })
    await store.openConversation('c1')
    expect(store.hasMore).toBe(true)
    api.listMessages.mockResolvedValueOnce({ results: [msg(3), msg(4)], has_more: false })
    await store.loadEarlier()
    expect(api.listMessages).toHaveBeenLastCalledWith('c1', { before: 5 })
    expect(store.messages.map((m) => m.id)).toEqual([3, 4, 5, 6])
    expect(store.hasMore).toBe(false)
  })

  it('openWithUser starts the conversation and adds it to the list once', async () => {
    api.startConversation.mockResolvedValue(conv('c9'))
    const store = useMessagesStore()
    await store.loadConversations()
    await store.openWithUser('u9')
    await store.openWithUser('u9')
    expect(store.conversations.filter((c) => c.id === 'c9')).toHaveLength(1)
    expect(store.activeId).toBe('c9')
  })

  it('ignores a thread response that arrives after the user switched conversation', async () => {
    let releaseFirst
    api.listMessages
      .mockImplementationOnce(
        () =>
          new Promise((resolve) => {
            releaseFirst = () => resolve({ results: [msg(1, false, 'OLD')], has_more: false })
          }),
      )
      .mockResolvedValueOnce({ results: [msg(9, false, 'NEW')], has_more: false })
    const store = useMessagesStore()
    const first = store.openConversation('c1')
    await store.openConversation('c2')
    releaseFirst()
    await first
    expect(store.messages.map((m) => m.content)).toEqual(['NEW'])
  })

  it('polls on an interval, skips hidden tabs, and stops cleanly', async () => {
    vi.useFakeTimers()
    const store = useMessagesStore()
    store.startPolling()
    await vi.advanceTimersByTimeAsync(POLL_INTERVAL_MS)
    expect(api.listConversations).toHaveBeenCalledTimes(1)
    Object.defineProperty(document, 'visibilityState', { value: 'hidden', configurable: true })
    await vi.advanceTimersByTimeAsync(POLL_INTERVAL_MS * 2)
    expect(api.listConversations).toHaveBeenCalledTimes(1)
    Object.defineProperty(document, 'visibilityState', { value: 'visible', configurable: true })
    store.stopPolling()
    await vi.advanceTimersByTimeAsync(POLL_INTERVAL_MS * 3)
    expect(api.listConversations).toHaveBeenCalledTimes(1)
  })

  it('a failed unread refresh never throws (the badge is best-effort)', async () => {
    api.getUnreadSummary.mockRejectedValue(new Error('down'))
    const store = useMessagesStore()
    await expect(store.refreshUnread()).resolves.toBeUndefined()
  })
})

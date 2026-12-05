import { defineStore } from 'pinia'
import { computed, ref } from 'vue'
import * as api from '@/services/Social/messages'

export const POLL_INTERVAL_MS = 5000

export const useMessagesStore = defineStore('socialMessages', () => {
  const conversations = ref([])
  const activeId = ref(null)
  const messages = ref([])
  const hasMore = ref(false)
  const unread = ref({ unread_messages: 0, unread_conversations: 0 })
  const loadingList = ref(false)
  const loadingThread = ref(false)
  const sending = ref(false)
  const listError = ref(null)
  const threadError = ref(null)
  let timer = null
  let threadSeq = 0

  const active = computed(() => conversations.value.find((c) => c.id === activeId.value) || null)
  const lastMessageId = () =>
    messages.value.length ? messages.value[messages.value.length - 1].id : 0

  // Merge by id so a poll that overlaps a send never shows a message twice.
  function mergeMessages(incoming) {
    const byId = new Map(messages.value.map((m) => [m.id, m]))
    for (const m of incoming) byId.set(m.id, m)
    messages.value = [...byId.values()].sort((a, b) => a.id - b.id)
  }

  async function refreshUnread() {
    try {
      unread.value = await api.getUnreadSummary()
    } catch {
      /* the badge is best-effort */
    }
  }

  async function loadConversations({ quiet = false } = {}) {
    if (!quiet) loadingList.value = true
    listError.value = null
    try {
      conversations.value = await api.listConversations()
    } catch (cause) {
      if (!quiet) listError.value = cause
    } finally {
      loadingList.value = false
    }
  }

  async function markRead() {
    const id = activeId.value
    if (!id || !messages.value.length) return
    const hasIncomingUnread = messages.value.some((m) => !m.is_mine)
    if (!hasIncomingUnread) return
    try {
      await api.markConversationRead(id, lastMessageId())
      const row = conversations.value.find((c) => c.id === id)
      if (row) row.unread_count = 0
      await refreshUnread()
    } catch {
      /* will be retried on the next poll */
    }
  }

  async function openConversation(id) {
    const seq = ++threadSeq
    activeId.value = id
    messages.value = []
    hasMore.value = false
    threadError.value = null
    loadingThread.value = true
    try {
      const page = await api.listMessages(id)
      if (seq !== threadSeq) return
      messages.value = page.results
      hasMore.value = page.has_more
      await markRead()
    } catch (cause) {
      if (seq === threadSeq) threadError.value = cause
    } finally {
      if (seq === threadSeq) loadingThread.value = false
    }
  }

  /** Start (or reopen) a conversation with a user, then open it. */
  async function openWithUser(userId) {
    const conversation = await api.startConversation(userId)
    if (!conversations.value.some((c) => c.id === conversation.id)) {
      conversations.value = [conversation, ...conversations.value]
    }
    await openConversation(conversation.id)
    return conversation
  }

  async function loadEarlier() {
    if (!activeId.value || !messages.value.length) return
    const id = activeId.value
    const page = await api.listMessages(id, { before: messages.value[0].id })
    if (id !== activeId.value) return
    mergeMessages(page.results)
    hasMore.value = page.has_more
  }

  async function send(content) {
    const id = activeId.value
    sending.value = true
    try {
      const message = await api.sendMessage(id, content)
      if (id === activeId.value) mergeMessages([message])
      await loadConversations({ quiet: true })
      return message
    } finally {
      sending.value = false
    }
  }

  async function poll() {
    await loadConversations({ quiet: true })
    await refreshUnread()
    const id = activeId.value
    if (!id) return
    try {
      const page = await api.listMessages(id, { after: lastMessageId() })
      if (id !== activeId.value || !page.results.length) return
      mergeMessages(page.results)
      await markRead()
    } catch {
      /* transient network errors are retried on the next tick */
    }
  }

  function startPolling() {
    stopPolling()
    timer = setInterval(() => {
      if (typeof document === 'undefined' || document.visibilityState !== 'hidden') poll()
    }, POLL_INTERVAL_MS)
  }
  function stopPolling() {
    if (timer) clearInterval(timer)
    timer = null
  }
  function closeConversation() {
    threadSeq++
    activeId.value = null
    messages.value = []
    hasMore.value = false
  }

  return {
    conversations,
    activeId,
    active,
    messages,
    hasMore,
    unread,
    loadingList,
    loadingThread,
    sending,
    listError,
    threadError,
    refreshUnread,
    loadConversations,
    openConversation,
    openWithUser,
    loadEarlier,
    send,
    poll,
    startPolling,
    stopPolling,
    closeConversation,
    markRead,
  }
})

<script setup>
import { computed, nextTick, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useConfirm } from 'primevue/useconfirm'
import { useToast } from 'primevue/usetoast'
import Button from 'primevue/button'
import Textarea from 'primevue/textarea'
import PageHeader from '@/components/ui/PageHeader.vue'
import StateBlock from '@/components/ui/StateBlock.vue'
import SocialTabs from '@/components/social/SocialTabs.vue'
import { useMessagesStore } from '@/stores/social/messagesStore'
import { blockUser } from '@/services/Social/messages'
import { parseApiError } from '@/services/Social/people'

const MAX_LENGTH = 4000
const store = useMessagesStore()
const route = useRoute()
const router = useRouter()
const toast = useToast()
const confirm = useConfirm()

const draft = ref('')
const sendError = ref('')
const startError = ref('')
const threadEl = ref(null)

const canSend = computed(
  () => draft.value.trim().length > 0 && draft.value.length <= MAX_LENGTH && !store.sending,
)
const fmt = new Intl.DateTimeFormat(undefined, { dateStyle: 'medium', timeStyle: 'short' })
const formatTime = (iso) => (iso ? fmt.format(new Date(iso)) : '')

async function scrollToEnd() {
  await nextTick()
  if (threadEl.value) threadEl.value.scrollTop = threadEl.value.scrollHeight
}
const nearBottom = () => {
  const el = threadEl.value
  return !el || el.scrollHeight - el.scrollTop - el.clientHeight < 120
}
watch(
  () => store.messages.length,
  (now, before) => {
    if (before === 0 || nearBottom()) scrollToEnd()
  },
)

async function select(id) {
  sendError.value = ''
  startError.value = ''
  draft.value = ''
  router.replace({ name: 'social-messages', query: { conversation: id } })
  await store.openConversation(id)
}
async function startWith(userId) {
  startError.value = ''
  try {
    const conversation = await store.openWithUser(userId)
    router.replace({ name: 'social-messages', query: { conversation: conversation.id } })
  } catch (cause) {
    const { message } = parseApiError(cause)
    startError.value = message || 'Could not start this conversation.'
  }
}
async function submit() {
  if (!canSend.value) return
  sendError.value = ''
  const text = draft.value
  try {
    await store.send(text)
    draft.value = ''
    scrollToEnd()
  } catch (cause) {
    const { fields, message } = parseApiError(cause)
    sendError.value = fields.content || message || 'Your message could not be sent.'
  }
}
function confirmBlock() {
  const other = store.active?.other_user
  if (!other?.id) return
  confirm.require({
    header: 'Block user',
    icon: 'pi pi-ban',
    acceptLabel: 'Block',
    rejectLabel: 'Cancel',
    acceptClass: 'p-button-danger',
    message: `Block ${other.full_name}? You will no longer be able to message each other, and any friendship or follow between you ends.`,
    accept: async () => {
      try {
        await blockUser(other.id)
        toast.add({ severity: 'success', summary: 'User blocked', life: 3000 })
        await store.loadConversations({ quiet: true })
      } catch (cause) {
        toast.add({
          severity: 'error',
          summary: 'Could not block user',
          detail: parseApiError(cause).message,
          life: 5000,
        })
      }
    },
  })
}

onMounted(async () => {
  await store.loadConversations()
  store.refreshUnread()
  store.startPolling()
  if (route.query.user) await startWith(String(route.query.user))
  else if (route.query.conversation) await store.openConversation(String(route.query.conversation))
})
onBeforeUnmount(() => {
  store.stopPolling()
  store.closeConversation()
})
</script>

<template>
  <div class="msg-page">
    <PageHeader
      eyebrow="Social"
      title="Messages"
      description="Private conversations with other So_Iam_Os members. New messages appear automatically every few seconds."
    />
    <SocialTabs />

    <StateBlock
      v-if="store.listError && !store.conversations.length"
      state="error"
      title="Could not load your conversations"
      message="Check your connection and try again."
      action-label="Try again"
      @action="store.loadConversations()"
    />
    <StateBlock
      v-else-if="store.loadingList && !store.conversations.length"
      state="loading"
      title="Loading conversations…"
    />

    <div v-else class="msg-layout" :class="{ 'has-active': !!store.activeId || !!startError }">
      <aside class="msg-list" aria-label="Conversations">
        <StateBlock
          v-if="!store.conversations.length"
          title="No conversations yet"
          message="Open someone from Discover members and press Message to start one."
        />
        <ul v-else>
          <li v-for="c in store.conversations" :key="c.id">
            <button
              type="button"
              :class="{ on: c.id === store.activeId }"
              :aria-current="c.id === store.activeId"
              @click="select(c.id)"
            >
              <span class="who">{{ c.other_user.full_name }}</span>
              <span v-if="c.unread_count" class="unread" :aria-label="`${c.unread_count} unread`">{{
                c.unread_count
              }}</span>
              <small class="preview">{{
                c.last_message
                  ? (c.last_message.is_mine ? 'You: ' : '') + c.last_message.preview
                  : 'No messages yet'
              }}</small>
            </button>
          </li>
        </ul>
      </aside>

      <section class="msg-thread" aria-label="Conversation">
        <StateBlock
          v-if="startError"
          state="error"
          title="Cannot open this conversation"
          :message="startError"
        />
        <StateBlock
          v-else-if="!store.activeId"
          title="Select a conversation"
          message="Choose a conversation on the left to read and reply."
        />
        <template v-else>
          <header class="thread-head">
            <Button
              class="back"
              icon="pi pi-arrow-left"
              text
              rounded
              aria-label="Back to conversations"
              @click="store.closeConversation()"
            />
            <h2>{{ store.active?.other_user.full_name || 'Conversation' }}</h2>
            <Button
              v-if="store.active"
              label="Block"
              icon="pi pi-ban"
              text
              size="small"
              severity="danger"
              @click="confirmBlock"
            />
          </header>

          <StateBlock
            v-if="store.threadError"
            state="error"
            title="Could not load messages"
            action-label="Try again"
            @action="store.openConversation(store.activeId)"
          />
          <div
            v-else
            ref="threadEl"
            class="thread-body"
            role="log"
            aria-live="polite"
            aria-label="Messages"
          >
            <Button
              v-if="store.hasMore"
              label="Load earlier messages"
              text
              size="small"
              @click="store.loadEarlier()"
            />
            <p v-if="store.loadingThread" class="muted">Loading…</p>
            <p v-else-if="!store.messages.length" class="muted">No messages yet. Say hello!</p>
            <div
              v-for="m in store.messages"
              :key="m.id"
              class="bubble"
              :class="m.is_mine ? 'mine' : 'theirs'"
            >
              <p>{{ m.content }}</p>
              <time :datetime="m.created_at">{{ formatTime(m.created_at) }}</time>
            </div>
          </div>

          <form class="composer" @submit.prevent="submit">
            <label for="msg-input">Message</label>
            <Textarea
              id="msg-input"
              v-model="draft"
              rows="2"
              auto-resize
              :maxlength="MAX_LENGTH"
              placeholder="Write a message — Enter to send, Shift+Enter for a new line"
              @keydown.enter.exact.prevent="submit"
            />
            <small v-if="sendError" class="error" role="alert">{{ sendError }}</small>
            <div class="composer__row">
              <small class="muted">{{ draft.length }}/{{ MAX_LENGTH }}</small>
              <Button
                type="submit"
                label="Send"
                icon="pi pi-send"
                :disabled="!canSend"
                :loading="store.sending"
              />
            </div>
          </form>
        </template>
      </section>
    </div>
  </div>
</template>

<style scoped>
.msg-page {
  max-width: 80rem;
  margin: 0 auto;
  padding: 1rem;
}
.msg-layout {
  display: grid;
  grid-template-columns: 20rem 1fr;
  gap: 1rem;
  min-height: 30rem;
}
.msg-list,
.msg-thread {
  border: 1px solid var(--p-content-border-color, #e2e8f0);
  border-radius: var(--ds-radius, 18px);
  background: var(--ds-surface, #fff);
}
.msg-list {
  padding: 0.5rem;
  overflow-y: auto;
  max-height: 36rem;
}
.msg-list ul {
  list-style: none;
  margin: 0;
  padding: 0;
  display: grid;
  gap: 0.15rem;
}
.msg-list button {
  all: unset;
  box-sizing: border-box;
  width: 100%;
  display: grid;
  grid-template-columns: 1fr auto;
  gap: 0.15rem 0.5rem;
  padding: 0.6rem 0.7rem;
  border-radius: var(--ds-radius-sm, 12px);
  cursor: pointer;
}
.msg-list button:hover {
  background: var(--p-content-hover-background, #f1f5f9);
}
.msg-list button:focus-visible {
  outline: 2px solid var(--ds-accent-1, #6366f1);
  outline-offset: -2px;
}
.msg-list button.on {
  background: color-mix(in srgb, var(--ds-accent-1, #6366f1) 14%, transparent);
}
.who {
  font-weight: 600;
}
.preview {
  grid-column: 1 / -1;
  color: var(--p-text-muted-color, #64748b);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.unread {
  background: var(--ds-accent-1, #6366f1);
  color: #fff;
  border-radius: 999px;
  font-size: 0.72rem;
  padding: 0 0.5rem;
  align-self: center;
}
.msg-thread {
  display: flex;
  flex-direction: column;
  min-height: 30rem;
}
.thread-head {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.5rem 0.75rem;
  border-bottom: 1px solid var(--p-content-border-color, #e2e8f0);
}
.thread-head h2 {
  flex: 1;
  margin: 0;
  font-size: 1rem;
}
.thread-head .back {
  display: none;
}
.thread-body {
  flex: 1;
  overflow-y: auto;
  max-height: 26rem;
  padding: 0.75rem;
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}
.bubble {
  max-width: 75%;
  padding: 0.5rem 0.75rem;
  border-radius: 14px;
  overflow-wrap: anywhere;
}
.bubble p {
  margin: 0;
  white-space: pre-wrap;
}
.bubble time {
  font-size: 0.7rem;
  opacity: 0.7;
}
.bubble.mine {
  align-self: flex-end;
  background: var(--ds-accent-1, #6366f1);
  color: #fff;
}
.bubble.theirs {
  align-self: flex-start;
  background: var(--p-content-hover-background, #f1f5f9);
}
.composer {
  display: grid;
  gap: 0.4rem;
  padding: 0.75rem;
  border-top: 1px solid var(--p-content-border-color, #e2e8f0);
}
.composer label {
  font-size: 0.8rem;
  font-weight: 600;
}
.composer__row {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.muted {
  color: var(--p-text-muted-color, #64748b);
}
.error {
  color: var(--ds-danger, #ef4444);
}
@media (max-width: 52rem) {
  .msg-layout {
    grid-template-columns: 1fr;
  }
  .msg-layout.has-active .msg-list {
    display: none;
  }
  .msg-layout:not(.has-active) .msg-thread {
    display: none;
  }
  .thread-head .back {
    display: inline-flex;
  }
}
</style>

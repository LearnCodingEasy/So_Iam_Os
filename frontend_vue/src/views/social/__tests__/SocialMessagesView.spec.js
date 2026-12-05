import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { DOMWrapper, flushPromises, mount, RouterLinkStub } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import PrimeVue from 'primevue/config'
import ToastService from 'primevue/toastservice'
import Button from 'primevue/button'
import ProgressSpinner from 'primevue/progressspinner'
import * as api from '@/services/Social/messages'
import SocialMessagesView from '../SocialMessagesView.vue'

const route = { query: {} }
const router = { replace: vi.fn() }
vi.mock('vue-router', () => ({ useRoute: () => route, useRouter: () => router }))
vi.mock('@/services/Social/messages', () => ({
  listConversations: vi.fn(),
  startConversation: vi.fn(),
  listMessages: vi.fn(),
  sendMessage: vi.fn(),
  markConversationRead: vi.fn(),
  getUnreadSummary: vi.fn(),
  blockUser: vi.fn(),
}))
vi.mock('primevue/useconfirm', () => ({ useConfirm: () => ({ require: (o) => o.accept?.() }) }))

if (!window.matchMedia) {
  window.matchMedia = () => ({
    matches: false,
    addEventListener() {},
    removeEventListener() {},
    addListener() {},
    removeListener() {},
  })
}
if (!window.ResizeObserver)
  window.ResizeObserver = class {
    observe() {}
    unobserve() {}
    disconnect() {}
  }

const conv = (id = 'c1', unread = 0) => ({
  id,
  other_user: { id: 'u2', full_name: 'Bob Builder' },
  unread_count: unread,
  last_message: {
    id: 2,
    preview: 'See you soon',
    is_mine: false,
    created_at: '2026-12-03T10:00:00Z',
  },
})
const msg = (id, mine, content) => ({
  id,
  content,
  is_mine: mine,
  created_at: '2026-12-03T10:00:00Z',
  sender: {},
})

let wrapper
const $ = (sel) => {
  const el = document.querySelector(sel)
  return el ? new DOMWrapper(el) : null
}
const body = () => document.body.textContent
async function mountView() {
  wrapper = mount(SocialMessagesView, {
    attachTo: document.body,
    global: {
      plugins: [PrimeVue, ToastService],
      components: { prime_button: Button, prime_progress_spinner: ProgressSpinner },
      stubs: {
        RouterLink: RouterLinkStub,
        PageHeader: { template: '<header />' },
      },
    },
  })
  await flushPromises()
}
const click = async (match) => {
  const el = [...document.querySelectorAll('button')].find((b) => b.textContent.includes(match))
  expect(el, `button "${match}"`).toBeTruthy()
  el.click()
  await flushPromises()
}

describe('SocialMessagesView', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
    vi.clearAllMocks()
    route.query = {}
    api.listConversations.mockResolvedValue([])
    api.getUnreadSummary.mockResolvedValue({ unread_messages: 0, unread_conversations: 0 })
    api.listMessages.mockResolvedValue({ results: [], has_more: false })
    api.markConversationRead.mockResolvedValue({})
  })
  afterEach(() => {
    wrapper?.unmount()
    document.body.innerHTML = ''
  })

  it('shows an empty state when there are no conversations', async () => {
    await mountView()
    expect(body()).toContain('No conversations yet')
    expect(body()).toContain('Select a conversation')
  })

  it('lists conversations with unread badges and opens a thread', async () => {
    api.listConversations.mockResolvedValue([conv('c1', 2)])
    api.listMessages.mockResolvedValue({
      results: [msg(1, false, 'Hello there'), msg(2, true, 'Hi Bob')],
      has_more: false,
    })
    await mountView()
    expect(body()).toContain('Bob Builder')
    expect(document.querySelector('.unread').textContent).toBe('2')
    await click('Bob Builder')
    expect(body()).toContain('Hello there')
    expect(document.querySelectorAll('.bubble.mine')).toHaveLength(1)
    expect(api.markConversationRead).toHaveBeenCalledWith('c1', 2)
    expect(router.replace).toHaveBeenCalledWith({
      name: 'social-messages',
      query: { conversation: 'c1' },
    })
  })

  it('sends a message, clears the box and keeps markup as plain text', async () => {
    api.listConversations.mockResolvedValue([conv()])
    api.sendMessage.mockResolvedValue(msg(3, true, '<b>bold</b> hi'))
    await mountView()
    await click('Bob Builder')
    expect(document.querySelector('button[type="submit"]').disabled).toBe(true) // empty draft
    await $('#msg-input').setValue('<b>bold</b> hi')
    expect(document.querySelector('button[type="submit"]').disabled).toBe(false)
    await click('Send')
    expect(api.sendMessage).toHaveBeenCalledWith('c1', '<b>bold</b> hi')
    expect($('#msg-input').element.value).toBe('')
    expect(document.querySelector('.bubble.mine p').innerHTML).toBe('&lt;b&gt;bold&lt;/b&gt; hi')
  })

  it('shows the server reason when sending is refused (e.g. blocked) and keeps the draft', async () => {
    api.listConversations.mockResolvedValue([conv()])
    api.sendMessage.mockRejectedValue({
      response: { status: 403, data: { detail: "You can't message this user." } },
    })
    await mountView()
    await click('Bob Builder')
    await $('#msg-input').setValue('hello')
    await click('Send')
    expect(body()).toContain("You can't message this user.")
    expect($('#msg-input').element.value).toBe('hello')
  })

  it('starts a conversation from ?user= (the Message button on a profile card)', async () => {
    route.query = { user: 'u2' }
    api.startConversation.mockResolvedValue(conv('c7'))
    await mountView()
    expect(api.startConversation).toHaveBeenCalledWith('u2')
    expect(api.listMessages).toHaveBeenCalledWith('c7')
    expect(router.replace).toHaveBeenCalledWith({
      name: 'social-messages',
      query: { conversation: 'c7' },
    })
  })

  it('explains why a conversation cannot be opened', async () => {
    route.query = { user: 'u2' }
    api.startConversation.mockRejectedValue({
      response: { status: 403, data: { detail: "You can't message this user." } },
    })
    await mountView()
    expect(body()).toContain('Cannot open this conversation')
    expect(body()).toContain("You can't message this user.")
  })

  it('blocks the other user after confirmation', async () => {
    api.listConversations.mockResolvedValue([conv()])
    api.blockUser.mockResolvedValue({})
    await mountView()
    await click('Bob Builder')
    await click('Block')
    expect(api.blockUser).toHaveBeenCalledWith('u2')
  })

  it('shows an error state with retry when conversations fail to load', async () => {
    api.listConversations.mockRejectedValueOnce(new Error('down'))
    await mountView()
    expect(body()).toContain('Could not load your conversations')
    api.listConversations.mockResolvedValue([conv()])
    await click('Try again')
    expect(body()).toContain('Bob Builder')
  })
})

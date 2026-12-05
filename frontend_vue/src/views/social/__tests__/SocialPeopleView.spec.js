import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { DOMWrapper, flushPromises, mount, RouterLinkStub } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import PrimeVue from 'primevue/config'
import Button from 'primevue/button'
import ProgressSpinner from 'primevue/progressspinner'
import ToastService from 'primevue/toastservice'
import * as api from '@/services/Social/people'
import SocialPeopleView from '../SocialPeopleView.vue'

vi.mock('@/services/Social/people', async (importOriginal) => ({
  ...(await importOriginal()),
  listPeople: vi.fn(),
  listCategories: vi.fn(),
  getPeopleFacets: vi.fn(),
  createPerson: vi.fn(),
  updatePerson: vi.fn(),
  archivePerson: vi.fn(),
  restorePerson: vi.fn(),
  deletePerson: vi.fn(),
  createCategory: vi.fn(),
  updateCategory: vi.fn(),
  archiveCategory: vi.fn(),
}))
// Confirmations are accepted immediately; the dialog UI itself belongs to PrimeVue.
vi.mock('@/services/Social/messages', () => ({ getUnreadSummary: vi.fn().mockResolvedValue({ unread_messages: 0, unread_conversations: 0 }) }))
vi.mock('primevue/useconfirm', () => ({
  useConfirm: () => ({ require: (options) => options.accept?.() }),
}))

const person = (over = {}) => ({
  id: 1,
  name: 'Ahmed Hassan',
  platform: 'linkedin',
  platform_display: 'LinkedIn',
  profile_url: 'https://linkedin.com/in/ahmed',
  industry: 'Software',
  tags: ['Django'],
  notes: 'Met at a talk',
  category: null,
  category_name: null,
  is_archived: false,
  ...over,
})
const facets = (over = {}) => ({
  total: 1,
  uncategorized: 1,
  archived: 0,
  platforms: ['linkedin'],
  industries: ['Software'],
  tags: ['Django'],
  ...over,
})

// jsdom has no matchMedia; PrimeVue's Select listens to it.
if (!window.matchMedia) {
  window.matchMedia = () => ({
    matches: false,
    addEventListener() {},
    removeEventListener() {},
    addListener() {},
    removeListener() {},
  })
}

if (!window.ResizeObserver) {
  window.ResizeObserver = class {
    observe() {}
    unobserve() {}
    disconnect() {}
  }
}

let wrapper
const $ = (selector) => {
  const el = document.querySelector(selector)
  return el ? new DOMWrapper(el) : null
}
const body = () => document.body.textContent
async function mountView() {
  wrapper = mount(SocialPeopleView, {
    attachTo: document.body,
    global: {
      plugins: [PrimeVue, ToastService],
      components: { prime_button: Button, prime_progress_spinner: ProgressSpinner }, // registered globally in main.js; StateBlock relies on them
      stubs: {
        RouterLink: RouterLinkStub,
        PageHeader: { template: '<header><slot name="actions" /></header>' },
        StatTile: {
          props: ['label', 'value'],
          template: '<div class="tile">{{ label }}: {{ value }}</div>',
        },
      },
    },
  })
  await flushPromises()
}
const click = async (text) => {
  const target = [...document.querySelectorAll('button')].find((b) => b.textContent.trim() === text)
  expect(target, `button "${text}"`).toBeTruthy()
  target.click()
  await flushPromises()
}

describe('SocialPeopleView', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
    vi.clearAllMocks()
    api.listPeople.mockResolvedValue([])
    api.listCategories.mockResolvedValue([])
    api.getPeopleFacets.mockResolvedValue(
      facets({ total: 0, uncategorized: 0, platforms: [], industries: [], tags: [] }),
    )
  })
  afterEach(() => {
    wrapper?.unmount()
    document.body.innerHTML = ''
  })

  it('shows a helpful empty state with an Add person action', async () => {
    await mountView()
    expect(body()).toContain('No people yet')
    await click('Add person')
    expect($('#p-name')).toBeTruthy()
    expect(body()).toContain('Required')
    expect(body()).toContain('Optional')
  })

  it('lists saved people with the result count', async () => {
    api.listPeople.mockResolvedValue([
      person(),
      person({ id: 2, name: 'Mona Said', platform: '', platform_display: '' }),
    ])
    api.getPeopleFacets.mockResolvedValue(facets({ total: 2 }))
    await mountView()
    expect(body()).toContain('Ahmed Hassan')
    expect(body()).toContain('Mona Said')
    expect(document.querySelector('[data-testid="results-count"]').textContent).toBe(
      'Showing 2 of 2 people',
    )
  })

  it('validates the name on the client without calling the API', async () => {
    await mountView()
    await click('Add person')
    $('#p-name')
      .element.closest('form')
      .dispatchEvent(new Event('submit', { cancelable: true }))
    await flushPromises()
    expect(body()).toContain('Enter a name.')
    expect(api.createPerson).not.toHaveBeenCalled()
  })

  it('creates a person with a clean payload and closes the dialog', async () => {
    api.createPerson.mockResolvedValue(person())
    await mountView()
    await click('Add person')
    await $('#p-name').setValue('  Ahmed Hassan ')
    await $('#p-tags').setValue('Django, , Vue ')
    $('#p-name')
      .element.closest('form')
      .dispatchEvent(new Event('submit', { cancelable: true }))
    await flushPromises()
    expect(api.createPerson).toHaveBeenCalledWith({
      name: 'Ahmed Hassan',
      platform: '',
      profile_url: '',
      industry: '',
      notes: '',
      category: null,
      tags: ['Django', 'Vue'],
    })
    expect(api.listPeople).toHaveBeenCalledTimes(2) // initial load + refresh after save
    expect($('#p-name')).toBeNull()
  })

  it('shows server-side field errors and keeps the dialog open', async () => {
    api.createPerson.mockRejectedValue({
      response: {
        data: { profile_url: ['Enter a valid link starting with http:// or https://.'] },
      },
    })
    await mountView()
    await click('Add person')
    await $('#p-name').setValue('X')
    await $('#p-url').setValue('javascript:alert(1)')
    $('#p-name')
      .element.closest('form')
      .dispatchEvent(new Event('submit', { cancelable: true }))
    await flushPromises()
    expect(body()).toContain('Enter a valid link starting with http')
    expect($('#p-name')).toBeTruthy()
  })

  it('searches (debounced), shows active filters and clears them', async () => {
    api.listPeople.mockResolvedValue([person()])
    api.getPeopleFacets.mockResolvedValue(facets())
    await mountView()
    await $('#people-search').setValue('ahm')
    await new Promise((r) => setTimeout(r, 400))
    await flushPromises()
    expect(api.listPeople).toHaveBeenLastCalledWith(expect.objectContaining({ search: 'ahm' }))
    expect(body()).toContain('1 active filter')
    await click('Clear filters')
    expect(api.listPeople).toHaveBeenLastCalledWith(expect.objectContaining({ search: '' }))
    expect($('#people-search').element.value).toBe('')
    expect(body()).not.toContain('active filter')
  })

  it('shows a no-matches state with a way out when filters hide everyone', async () => {
    api.getPeopleFacets.mockResolvedValue(facets({ total: 3 }))
    await mountView()
    await $('#people-search').setValue('zzz')
    await new Promise((r) => setTimeout(r, 400))
    await flushPromises()
    expect(body()).toContain('No matches')
  })

  it('archives a person after confirmation', async () => {
    api.listPeople.mockResolvedValue([person()])
    api.getPeopleFacets.mockResolvedValue(facets())
    api.archivePerson.mockResolvedValue(person({ is_archived: true }))
    await mountView()
    document.querySelector('[aria-label="Archive Ahmed Hassan"]').click()
    await flushPromises()
    expect(api.archivePerson).toHaveBeenCalledWith(1)
  })

  it('opens the details drawer and only links http(s) profile URLs', async () => {
    api.listPeople.mockResolvedValue([
      person({ profile_url: 'javascript:alert(1)' }),
      person({ id: 2, name: 'Safe', profile_url: 'https://x.com/a' }),
    ])
    api.getPeopleFacets.mockResolvedValue(facets({ total: 2 }))
    await mountView()
    await click('Safe')
    const link = document.querySelector('.detail a')
    expect(link.getAttribute('href')).toBe('https://x.com/a')
    expect(link.getAttribute('rel')).toContain('noopener')
  })

  it('shows an error state with retry when the first load fails', async () => {
    api.listPeople.mockRejectedValueOnce(new Error('down'))
    await mountView()
    expect(body()).toContain('Could not load your people')
    api.listPeople.mockResolvedValue([person()])
    api.getPeopleFacets.mockResolvedValue(facets())
    await click('Try again')
    expect(body()).toContain('Ahmed Hassan')
  })
})

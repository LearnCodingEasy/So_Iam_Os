import { beforeEach, describe, expect, it, vi } from 'vitest'
import { createPinia, setActivePinia } from 'pinia'
import * as api from '@/services/Social/people'
import { usePeopleStore } from '../peopleStore'

vi.mock('@/services/Social/people', () => ({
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

const facets = { total: 1, uncategorized: 1, archived: 0, platforms: [], industries: [], tags: [] }

describe('people store', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
    vi.clearAllMocks()
    api.listPeople.mockResolvedValue([{ id: 1, name: 'Sara' }])
    api.listCategories.mockResolvedValue([{ id: 9, name: 'Mentors', people_count: 0 }])
    api.getPeopleFacets.mockResolvedValue(facets)
  })

  it('loadAll fills people, sections and facets', async () => {
    const store = usePeopleStore()
    await store.loadAll()
    expect(store.people).toHaveLength(1)
    expect(store.categories[0].name).toBe('Mentors')
    expect(store.facets.total).toBe(1)
    expect(store.loading).toBe(false)
  })

  it('exposes a load failure instead of throwing from loadAll', async () => {
    api.listPeople.mockRejectedValue(new Error('down'))
    const store = usePeopleStore()
    await store.loadAll()
    expect(store.error).toBeTruthy()
    expect(store.loading).toBe(false)
  })

  it('setFilter refetches with the new filter; resetFilters clears everything', async () => {
    const store = usePeopleStore()
    await store.setFilter('search', 'ahm')
    expect(api.listPeople).toHaveBeenLastCalledWith(expect.objectContaining({ search: 'ahm' }))
    await store.setFilters({ platform: 'linkedin', tag: 'vue' })
    expect(store.activeFilterCount).toBe(3)
    expect(store.hasAnyFilter).toBe(true)
    await store.resetFilters()
    expect(store.activeFilterCount).toBe(0)
    expect(store.hasAnyFilter).toBe(false)
    expect(api.listPeople).toHaveBeenLastCalledWith(
      expect.objectContaining({ search: '', platform: '', tag: '' }),
    )
  })

  it('section / archived selection does not count as an active toolbar filter', async () => {
    const store = usePeopleStore()
    await store.setFilters({ category: '9', archived: 'only' })
    expect(store.activeFilterCount).toBe(0)
    expect(store.hasAnyFilter).toBe(true)
    await store.resetFilters({ keepCategory: true })
    expect(store.filters.category).toBe('9')
  })

  it('creates or updates, then refreshes list, sections and facets', async () => {
    api.createPerson.mockResolvedValue({ id: 2 })
    api.updatePerson.mockResolvedValue({ id: 1 })
    const store = usePeopleStore()
    await store.savePerson(null, { name: 'New' })
    expect(api.createPerson).toHaveBeenCalledWith({ name: 'New' })
    await store.savePerson(1, { name: 'Edit' })
    expect(api.updatePerson).toHaveBeenCalledWith(1, { name: 'Edit' })
    expect(api.listPeople).toHaveBeenCalledTimes(2)
    expect(api.getPeopleFacets).toHaveBeenCalledTimes(2)
    expect(store.saving).toBe(false)
  })

  it('propagates save errors and resets saving', async () => {
    const failure = { response: { data: { name: ['Required.'] } } }
    api.createPerson.mockRejectedValue(failure)
    const store = usePeopleStore()
    await expect(store.savePerson(null, {})).rejects.toBe(failure)
    expect(store.saving).toBe(false)
  })

  it('archiving the selected section clears that section filter', async () => {
    api.archiveCategory.mockResolvedValue({ people_unassigned: 2 })
    const store = usePeopleStore()
    await store.setFilter('category', '9')
    await store.archiveCategory(9)
    expect(store.filters.category).toBe('')
  })

  it('ignores a stale response that arrives after a newer request', async () => {
    let releaseFirst
    api.listPeople
      .mockImplementationOnce(
        () =>
          new Promise((resolve) => {
            releaseFirst = () => resolve([{ id: 1, name: 'OLD' }])
          }),
      )
      .mockResolvedValueOnce([{ id: 2, name: 'NEW' }])
    const store = usePeopleStore()
    const first = store.fetchPeople()
    await store.fetchPeople()
    releaseFirst()
    await first
    expect(store.people.map((p) => p.name)).toEqual(['NEW'])
  })
})

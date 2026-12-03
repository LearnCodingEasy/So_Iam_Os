import { defineStore } from 'pinia'
import { computed, ref } from 'vue'
import * as api from '@/services/Social/people'

const emptyFilters = () => ({
  search: '',
  category: '', // '' = all, 'none' = uncategorized, otherwise a section id
  platform: '',
  industry: '',
  tag: '',
  archived: '', // '' = active only, 'only' = archived
})

export const usePeopleStore = defineStore('socialPeople', () => {
  const people = ref([])
  const categories = ref([])
  const facets = ref({
    total: 0,
    uncategorized: 0,
    archived: 0,
    platforms: [],
    industries: [],
    tags: [],
  })
  const filters = ref(emptyFilters())
  const loading = ref(false)
  const saving = ref(false)
  const error = ref(null)
  let requestSeq = 0

  // The badge counts the toolbar filters; the section / archived selection lives in the side rail.
  const RAIL_KEYS = ['category', 'archived']
  const activeFilterCount = computed(
    () =>
      Object.entries(filters.value).filter(
        ([key, value]) => !RAIL_KEYS.includes(key) && value !== '',
      ).length,
  )
  const hasAnyFilter = computed(() => Object.values(filters.value).some((value) => value !== ''))

  async function fetchPeople() {
    const seq = ++requestSeq
    loading.value = true
    error.value = null
    try {
      const rows = await api.listPeople(filters.value)
      if (seq === requestSeq) people.value = Array.isArray(rows) ? rows : rows?.results || []
    } catch (cause) {
      if (seq === requestSeq) error.value = cause
      throw cause
    } finally {
      if (seq === requestSeq) loading.value = false
    }
  }

  async function fetchMeta() {
    const [cats, fac] = await Promise.all([api.listCategories(), api.getPeopleFacets()])
    categories.value = Array.isArray(cats) ? cats : cats?.results || []
    facets.value = fac
  }

  async function loadAll() {
    loading.value = true
    error.value = null
    try {
      await Promise.all([fetchMeta(), fetchPeople()])
    } catch (cause) {
      error.value = cause
    } finally {
      loading.value = false
    }
  }

  // Counts, section list and filter options must follow every change.
  const refresh = () => Promise.all([fetchMeta(), fetchPeople()])

  async function withSaving(fn) {
    saving.value = true
    try {
      const result = await fn()
      await refresh()
      return result
    } finally {
      saving.value = false
    }
  }

  const savePerson = (id, payload) =>
    withSaving(() => (id ? api.updatePerson(id, payload) : api.createPerson(payload)))
  const archivePerson = (id) => withSaving(() => api.archivePerson(id))
  const restorePerson = (id) => withSaving(() => api.restorePerson(id))
  const removePerson = (id) => withSaving(() => api.deletePerson(id))
  const saveCategory = (id, payload) =>
    withSaving(() => (id ? api.updateCategory(id, payload) : api.createCategory(payload)))
  async function archiveCategory(id) {
    const result = await withSaving(() => api.archiveCategory(id))
    if (String(filters.value.category) === String(id)) filters.value.category = ''
    await fetchPeople()
    return result
  }

  function setFilter(key, value) {
    filters.value = { ...filters.value, [key]: value ?? '' }
    return fetchPeople()
  }
  function setFilters(patch) {
    filters.value = { ...filters.value, ...patch }
    return fetchPeople()
  }
  function resetFilters({ keepCategory = false } = {}) {
    const category = keepCategory ? filters.value.category : ''
    filters.value = { ...emptyFilters(), category }
    return fetchPeople()
  }

  return {
    people,
    categories,
    facets,
    filters,
    loading,
    saving,
    error,
    activeFilterCount,
    hasAnyFilter,
    fetchPeople,
    loadAll,
    savePerson,
    archivePerson,
    restorePerson,
    removePerson,
    saveCategory,
    archiveCategory,
    setFilter,
    setFilters,
    resetFilters,
  }
})

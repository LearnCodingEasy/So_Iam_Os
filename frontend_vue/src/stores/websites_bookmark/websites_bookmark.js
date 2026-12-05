import { computed, reactive, ref } from 'vue'
import { defineStore } from 'pinia'
import websitesBookmarkService from '@/services/websites_bookmark/websites_bookmark'

function unwrapItem(data) {
  return data?.results ?? data?.items ?? data
}

function getId(item) {
  return item?.id ?? item?.pk
}

function upsert(items, item) {
  const id = getId(item)
  if (id == null) return items

  const index = items.findIndex((entry) => getId(entry) === id)
  if (index === -1) return [item, ...items]

  const next = [...items]
  next[index] = { ...next[index], ...item }
  return next
}

export const useWebsitesBookmarkStore = defineStore('websites_bookmark', () => {
  const bookmarks = ref([])
  const currentBookmark = ref(null)
  const loading = ref(false)
  const submitting = ref(false)
  const error = ref('')
  const filters = reactive({
    search: '',
    category: '',
    tag: '',
    folder: '',
    ordering: '-created_at',
    is_favorite: '',
    is_archived: false,
  })
  const pagination = reactive({
    count: 0,
    next: null,
    previous: null,
    page: 1,
    pageSize: 20,
  })

  const filteredResults = computed(() => bookmarks.value)

  const stats = computed(() => {
    const items = bookmarks.value
    const uniqueValues = (key) => [
      ...new Set(
        items.flatMap((item) => {
          const value = item?.[key]
          return Array.isArray(value) ? value : value ? [value] : []
        }),
      ),
    ]

    return {
      total: pagination.count || items.length,
      favorites: items.filter((item) => item.is_favorite).length,
      archived: items.filter((item) => item.is_archived).length,
      categories: uniqueValues('category'),
      tags: uniqueValues('tags'),
    }
  })

  function queryParams(overrides = {}) {
    return {
      ...filters,
      page: pagination.page,
      page_size: pagination.pageSize,
      ...overrides,
    }
  }

  async function fetchBookmarks(overrides = {}) {
    loading.value = true
    error.value = ''
    try {
      const data = await websitesBookmarkService.list(queryParams(overrides))
      const rows = Array.isArray(data) ? data : (data?.results ?? data?.items ?? [])
      bookmarks.value = rows
      pagination.count = data?.count ?? data?.total ?? rows.length
      pagination.next = data?.next ?? null
      pagination.previous = data?.previous ?? null
      return data
    } catch (err) {
      error.value = err.message
      throw err
    } finally {
      loading.value = false
    }
  }

  async function fetchBookmark(id) {
    error.value = ''
    try {
      const data = unwrapItem(await websitesBookmarkService.get(id))
      currentBookmark.value = data
      return data
    } catch (err) {
      error.value = err.message
      throw err
    }
  }

  async function createBookmark(payload) {
    submitting.value = true
    error.value = ''
    try {
      const item = unwrapItem(await websitesBookmarkService.create(payload))
      bookmarks.value = upsert(bookmarks.value, item)
      pagination.count += 1
      return item
    } catch (err) {
      error.value = err.message
      throw err
    } finally {
      submitting.value = false
    }
  }

  async function updateBookmark(id, payload, { replace = false } = {}) {
    submitting.value = true
    error.value = ''
    try {
      const response = replace
        ? await websitesBookmarkService.update(id, payload)
        : await websitesBookmarkService.patch(id, payload)
      const item = unwrapItem(response)
      bookmarks.value = upsert(bookmarks.value, item)
      if (getId(currentBookmark.value) === id) {
        currentBookmark.value = { ...currentBookmark.value, ...item }
      }
      return item
    } catch (err) {
      error.value = err.message
      throw err
    } finally {
      submitting.value = false
    }
  }

  async function deleteBookmark(id) {
    submitting.value = true
    error.value = ''
    try {
      await websitesBookmarkService.remove(id)
      bookmarks.value = bookmarks.value.filter((item) => getId(item) !== id)
      pagination.count = Math.max(0, pagination.count - 1)
      if (getId(currentBookmark.value) === id) currentBookmark.value = null
    } catch (err) {
      error.value = err.message
      throw err
    } finally {
      submitting.value = false
    }
  }

  async function toggleFavorite(item) {
    const id = getId(item)
    const updated = await websitesBookmarkService.setFavorite(id, !item.is_favorite)
    const result = unwrapItem(updated)
    bookmarks.value = upsert(bookmarks.value, result)
    return result
  }

  async function toggleArchived(item) {
    const id = getId(item)
    const updated = await websitesBookmarkService.setArchived(id, !item.is_archived)
    const result = unwrapItem(updated)
    bookmarks.value = upsert(bookmarks.value, result)
    return result
  }

  function clearError() {
    error.value = ''
  }

  return {
    bookmarks,
    currentBookmark,
    loading,
    submitting,
    error,
    filters,
    pagination,
    filteredResults,
    stats,
    fetchBookmarks,
    fetchBookmark,
    createBookmark,
    updateBookmark,
    deleteBookmark,
    toggleFavorite,
    toggleArchived,
    clearError,
  }
})

export default useWebsitesBookmarkStore

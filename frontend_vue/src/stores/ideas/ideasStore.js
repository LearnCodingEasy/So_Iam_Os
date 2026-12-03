import { defineStore } from 'pinia'
import { ref } from 'vue'
import * as ideasApi from '@/services/Ideas/ideas'

export const useIdeasStore = defineStore('ideas', () => {
  const items = ref([])
  const count = ref(0)
  const loading = ref(false)
  const saving = ref(false)
  const error = ref(null)

  async function fetchIdeas(params = {}) {
    loading.value = true
    error.value = null
    try {
      const page = await ideasApi.listIdeasPage(params)
      items.value = Array.isArray(page) ? page : page?.results || []
      count.value = page?.count ?? items.value.length
      return items.value
    } catch (cause) {
      error.value = cause
      throw cause
    } finally {
      loading.value = false
    }
  }

  async function createIdea(payload) {
    saving.value = true
    try {
      const idea = await ideasApi.createIdea(payload)
      items.value = [idea, ...items.value]
      count.value += 1
      return idea
    } finally {
      saving.value = false
    }
  }

  async function updateIdea(id, payload) {
    saving.value = true
    try {
      const idea = await ideasApi.updateIdea(id, payload)
      items.value = items.value.map((item) => (String(item.id) === String(id) ? idea : item))
      return idea
    } finally {
      saving.value = false
    }
  }

  async function removeIdea(id) {
    await ideasApi.deleteIdea(id)
    items.value = items.value.filter((item) => String(item.id) !== String(id))
    count.value = Math.max(0, count.value - 1)
  }

  async function replaceIdea(idea) {
    items.value = items.value.map((item) => (String(item.id) === String(idea.id) ? idea : item))
    return idea
  }

  return {
    items, count, loading, saving, error,
    fetchIdeas, createIdea, updateIdea, removeIdea, replaceIdea,
  }
})

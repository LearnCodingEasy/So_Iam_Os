<template>
  <main class="websites-bookmark-page" dir="rtl">
    <WebsitesBookmark
      :initial-category="routeCategory"
      :initial-folder="routeFolder"
      :initial-tag="routeTag"
    />
  </main>
</template>

<script setup>
import { computed, onMounted, watch } from 'vue'
import { useRoute } from 'vue-router'
import WebsitesBookmark from '@/components/websites_bookmark/websites_bookmark.vue'
import { useWebsitesBookmarkStore } from '@/stores/websites_bookmark/websites_bookmark'

const route = useRoute()
const store = useWebsitesBookmarkStore()

const normalizeQueryValue = (value) => (typeof value === 'string' ? value.trim() : '')

const routeCategory = computed(() => normalizeQueryValue(route.query.category))
const routeFolder = computed(() => normalizeQueryValue(route.query.folder))
const routeTag = computed(() => normalizeQueryValue(route.query.tag))

const syncFiltersFromRoute = () => {
  store.filters.search = normalizeQueryValue(route.query.search)
  store.filters.category = routeCategory.value
  store.filters.folder = routeFolder.value
  store.filters.tag = routeTag.value
}

onMounted(async () => {
  syncFiltersFromRoute()
  await Promise.allSettled([
    store.fetchBookmarks(),
    typeof store.fetchFacets === 'function' ? store.fetchFacets() : Promise.resolve(),
  ])
})

watch(
  () => [route.query.search, route.query.category, route.query.folder, route.query.tag],
  () => {
    syncFiltersFromRoute()
    store.fetchBookmarks().catch(() => {})
  },
)
</script>

<template>
  <main class="websites-bookmark-page" dir="rtl">
    <WebsitesBookmark />
  </main>
</template>

<script setup>
import { onMounted, watch } from 'vue'
import { useRoute } from 'vue-router'
import WebsitesBookmark from '@/components/websites_bookmark/websites_bookmark.vue'
import { useWebsitesBookmarkStore } from '@/stores/websites_bookmark/websites_bookmark'

const route = useRoute()
const store = useWebsitesBookmarkStore()

onMounted(() => {
  if (typeof route.query.search === 'string') {
    store.filters.search = route.query.search
  }
  store.fetchBookmarks().catch(() => {})
})

watch(
  () => route.query.search,
  (search) => {
    store.filters.search = typeof search === 'string' ? search : ''
  },
)
</script>

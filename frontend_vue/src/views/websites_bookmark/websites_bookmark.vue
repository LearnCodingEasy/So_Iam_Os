<template>
  <main class="websites-bookmark-page" dir="rtl">
    <header class="websites-bookmark-page__header">
      <div>
        <p class="websites-bookmark-page__eyebrow">مكتبتك على الويب</p>
        <h1>الإشارات المرجعية</h1>
        <p>احفظ المواقع المهمة ونظّمها في مكان واحد.</p>
      </div>
    </header>

    <section class="websites-bookmark-page__stats" aria-label="إحصائيات الإشارات">
      <article class="bookmark-stat">
        <span>الإجمالي</span>
        <strong>{{ stats.total }}</strong>
      </article>
      <article class="bookmark-stat">
        <span>المفضلة في النتائج الحالية</span>
        <strong>{{ stats.favorites }}</strong>
      </article>
      <article class="bookmark-stat">
        <span>المؤرشفة في النتائج الحالية</span>
        <strong>{{ stats.archived }}</strong>
      </article>
      <article class="bookmark-stat">
        <span>التصنيفات المعروضة</span>
        <strong>{{ stats.categories.length }}</strong>
      </article>
    </section>

    <WebsitesBookmark />
  </main>
</template>

<script setup>
import { onMounted, watch } from 'vue'
import { useRoute } from 'vue-router'
import { storeToRefs } from 'pinia'
import WebsitesBookmark from '@/components/websites_bookmark/websites_bookmark.vue'
import { useWebsitesBookmarkStore } from '@/stores/websites_bookmark/websites_bookmark'

const route = useRoute()
const store = useWebsitesBookmarkStore()
const { stats } = storeToRefs(store)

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

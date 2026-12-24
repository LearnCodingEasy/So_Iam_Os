<!-- src/components/websites_bookmark/websites_bookmark.vue -->
<template>
  <div class="websites-bookmark min-h-screen flex bg-[#FAFAFB] text-[#111827]" dir="rtl">
    <div
      v-if="mobileSidebarOpen"
      class="fixed inset-0 bg-[#111827]/35 z-30 lg:hidden"
      @click="mobileSidebarOpen = false"
    />

    <BookmarkSidebar
      :collapsed="sidebarCollapsed"
      :mobile-open="mobileSidebarOpen"
      :nav-items="navItems"
      :active-nav="activeNav"
      :folders="facets.folders || []"
      :tags="facets.tags || []"
      :selected-folder="filters.folder || ''"
      :selected-tag="filters.tag || ''"
      :total-count="stats?.total ?? pagination.count ?? 0"
      :favorites-count="stats?.favorites ?? 0"
      @toggle-collapse="toggleSidebar"
      @select-nav="handleSelectNav"
      @select-folder="handleSelectFolder"
      @select-tag="handleSelectTag"
    />

    <div class="flex-1 flex flex-col min-w-0 bg-white">
      <BookmarkToolbar
        :search="filters.search || ''"
        :is-favorite="filters.is_favorite || ''"
        :ordering="filters.ordering || 'sort_order'"
        :view-mode="viewMode"
        :sidebar-collapsed="sidebarCollapsed"
        :reorder-mode="reorderMode"
        @update:search="filters.search = $event"
        @update:is-favorite="filters.is_favorite = $event"
        @update:ordering="filters.ordering = $event"
        @update:view-mode="viewMode = $event"
        @open-desktop-sidebar="sidebarCollapsed = false"
        @open-mobile-sidebar="mobileSidebarOpen = true"
        @toggle-reorder="toggleReorderMode"
        @create="openCreate"
      />

      <main class="flex-1 px-6 py-5 flex flex-col gap-5 max-w-[1600px] w-full mx-auto">
        <!-- Section Title + Horizontal Category Pills -->
        <section class="flex flex-col gap-3.5">
          <div class="flex items-center justify-between gap-3">
            <div class="flex items-center gap-2.5">
              <h1 class="text-[19px] font-bold text-[#111827]">{{ sectionTitle }}</h1>
              <span class="text-[13px] font-medium tabular-nums text-[#9CA3AF]">
                {{ pagination.count ?? orderedList.length }}
              </span>
            </div>

            <button
              v-if="hasActiveFilters"
              type="button"
              class="text-[12.5px] font-medium text-[#4B5563] hover:text-[#111827]"
              @click="resetFilters"
            >
              إعادة ضبط التصفية
            </button>
          </div>

          <div
            v-if="categoryList.length"
            class="flex items-center gap-2 overflow-x-auto no-scrollbar pb-0.5"
          >
            <button
              type="button"
              @click="selectCategory('')"
              :class="[
                'shrink-0 px-3.5 py-1.5 rounded-full text-[12.5px] border transition-colors',
                !filters.category
                  ? 'bg-[#111827] text-white border-[#111827] font-medium'
                  : 'bg-white text-[#4B5563] border-[#E5E7EB] hover:bg-[#F9FAFB]',
              ]"
            >
              الكل
            </button>
            <button
              v-for="cat in categoryList"
              :key="cat.name"
              type="button"
              @click="selectCategory(cat.name)"
              :class="[
                'shrink-0 px-3.5 py-1.5 rounded-full text-[12.5px] border transition-colors',
                filters.category === cat.name
                  ? 'bg-[#111827] text-white border-[#111827] font-medium'
                  : 'bg-white text-[#4B5563] border-[#E5E7EB] hover:bg-[#F9FAFB]',
              ]"
            >
              {{ cat.name }}
            </button>
          </div>
        </section>

        <!-- Loading -->
        <section
          v-if="loading && !orderedList.length"
          class="py-16 rounded-2xl bg-[#F9FAFB] text-center"
        >
          <i class="pi pi-spin pi-spinner text-2xl text-[#6B7280]" aria-hidden="true"></i>
        </section>

        <!-- Empty -->
        <section
          v-else-if="!orderedList.length"
          class="py-16 border border-dashed border-[#E5E7EB] rounded-2xl bg-[#FAFAFB] text-center flex flex-col items-center gap-3"
        >
          <p class="text-[14px] font-medium text-[#374151]">
            لا توجد إشارات مطابقة للتصفية الحالية
          </p>
          <button
            type="button"
            class="px-4 py-2 rounded-xl bg-[#111827] text-white text-[13px] font-medium"
            @click="openCreate"
          >
            إضافة إشارة
          </button>
        </section>

        <!-- Grid (matches reference airy spacing) -->
        <section
          v-else-if="viewMode === 'grid'"
          class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6 items-stretch"
        >
          <BookmarkCard
            v-for="(item, idx) in orderedList"
            :key="item.id ?? item.pk"
            :item="item"
            :index="idx"
            :reorder-mode="reorderMode"
            @visit="handleVisit"
            @copy="handleCopy"
            @similar="handleOpenSimilar"
            @toggle-favorite="handleToggleFavorite"
            @edit="openEdit"
            @delete="handleDelete"
            @move-up="moveItem($event, -1)"
            @move-down="moveItem($event, 1)"
          />
        </section>

        <!-- List -->
        <BookmarkList
          v-else
          :items="orderedList"
          @visit="handleVisit"
          @copy="handleCopy"
          @similar="handleOpenSimilar"
          @toggle-favorite="handleToggleFavorite"
          @edit="openEdit"
          @delete="handleDelete"
        />

        <BookmarkPagination
          v-if="pagination.count > pagination.pageSize"
          :page="pagination.page"
          :count="pagination.count"
          :has-prev="Boolean(pagination.previous)"
          :has-next="Boolean(pagination.next)"
          :loading="loading"
          @change="changePage"
        />
      </main>
    </div>

    <BookmarkFormDialog
      v-model:visible="formOpen"
      :initial-data="editingItem"
      :is-edit="Boolean(editingItem)"
      :submitting="submitting"
      @save="handleSave"
    />

    <Dialog
      v-model:visible="similarOpen"
      modal
      dir="rtl"
      header="الروابط المشابهة والبدائل"
      :style="{ width: '34rem', maxWidth: '94vw' }"
    >
      <div class="flex flex-col gap-4">
        <div v-if="similarPayload.manual_alternatives?.length" class="flex flex-col gap-2">
          <h3 class="text-[13px] font-bold text-[#111827]">بدائل يدوية</h3>
          <a
            v-for="alt in similarPayload.manual_alternatives"
            :key="alt.url"
            :href="safeUrl(alt.url)"
            target="_blank"
            rel="noopener noreferrer"
            class="p-3 rounded-xl border border-[#E5E7EB] hover:bg-[#F9FAFB]"
          >
            <div class="text-[13px] font-semibold">{{ alt.title || alt.url }}</div>
            <div class="text-[12px] text-[#6B7280]">{{ alt.reasons?.[0] }}</div>
          </a>
        </div>
        <div v-if="similarPayload.similar_bookmarks?.length" class="flex flex-col gap-2">
          <h3 class="text-[13px] font-bold text-[#111827]">روابط مشابهة</h3>
          <a
            v-for="sim in similarPayload.similar_bookmarks"
            :key="sim.id"
            :href="safeUrl(sim.url)"
            target="_blank"
            rel="noopener noreferrer"
            class="p-3 rounded-xl border border-[#E5E7EB] hover:bg-[#F9FAFB]"
          >
            <div class="text-[13px] font-semibold">{{ sim.title }}</div>
            <div class="text-[12px] text-[#6B7280]">{{ sim.reasons?.join(' • ') }}</div>
          </a>
        </div>
      </div>
    </Dialog>
  </div>
</template>

<script setup>
import { computed, onBeforeUnmount, ref, watch } from 'vue'
import { storeToRefs } from 'pinia'
import Dialog from 'primevue/dialog'
import { useWebsitesBookmarkStore } from '@/stores/websites_bookmark/websites_bookmark'
import { toastNotify } from '@/services/Shared/toastService'
import BookmarkSidebar from './BookmarkSidebar.vue'
import BookmarkToolbar from './BookmarkToolbar.vue'
import BookmarkCard from './BookmarkCard.vue'
import BookmarkList from './BookmarkList.vue'
import BookmarkFormDialog from './BookmarkFormDialog.vue'
import BookmarkPagination from './BookmarkPagination.vue'

const store = useWebsitesBookmarkStore()
const { bookmarks, loading, submitting, error, filters, pagination, stats } = storeToRefs(store)

const sidebarCollapsed = ref(false)
const mobileSidebarOpen = ref(false)
const viewMode = ref('grid')
const reorderMode = ref(false)
const orderedList = ref([])

const formOpen = ref(false)
const editingItem = ref(null)

const similarOpen = ref(false)
const similarPayload = ref({ manual_alternatives: [], similar_bookmarks: [] })

const facets = computed(() => store.facets || { folders: [], tags: [], categories: [] })
const categoryList = computed(() => facets.value.categories || [])

const activeNav = computed(() => {
  if (filters.value.is_archived === 'true') return 'archived'
  if (filters.value.is_favorite === 'true') return 'favorites'
  if (filters.value.link_kind === 'external') return 'external'
  if (filters.value.link_kind === 'module') return 'module'
  return 'all'
})

const navItems = computed(() => [
  { id: 'all', label: 'كل الإشارات', icon: 'pi pi-bookmark', count: stats.value?.total ?? null },
  { id: 'favorites', label: 'المفضلة', icon: 'pi pi-star', count: stats.value?.favorites ?? null },
  { id: 'external', label: 'روابط خارجية', icon: 'pi pi-external-link', count: null },
  { id: 'module', label: 'وحدات داخلية', icon: 'pi pi-th-large', count: null },
  { id: 'archived', label: 'الأرشيف', icon: 'pi pi-inbox', count: null },
])

const sectionTitle = computed(() => {
  if (filters.value.category) return filters.value.category
  if (filters.value.folder) return `مجلد: ${filters.value.folder}`
  if (filters.value.tag) return `وسم: #${filters.value.tag}`
  return navItems.value.find((n) => n.id === activeNav.value)?.label || 'الإشارات المرجعية'
})

const hasActiveFilters = computed(() =>
  Boolean(
    filters.value.search ||
    filters.value.is_favorite ||
    filters.value.category ||
    filters.value.folder ||
    filters.value.tag ||
    filters.value.link_kind ||
    filters.value.is_archived,
  ),
)

watch(
  bookmarks,
  (val) => {
    orderedList.value = [...(val || [])]
  },
  { immediate: true },
)

watch(error, (msg) => {
  if (!msg) return
  toastNotify.error('تعذّر إتمام العملية', msg)
  store.clearError?.()
})

let debounceTimer
watch(
  () => [
    filters.value.search,
    filters.value.ordering,
    filters.value.is_favorite,
    filters.value.category,
    filters.value.link_kind,
    filters.value.folder,
    filters.value.tag,
    filters.value.is_archived,
  ],
  () => {
    window.clearTimeout(debounceTimer)
    pagination.value.page = 1
    debounceTimer = window.setTimeout(() => {
      store.fetchBookmarks().catch(() => {})
    }, 250)
  },
)

onBeforeUnmount(() => window.clearTimeout(debounceTimer))

function safeUrl(value) {
  if (!value) return '#'
  try {
    const parsed = new URL(value, window.location.origin)
    if (parsed.protocol === 'http:' || parsed.protocol === 'https:') return parsed.href
    return '#'
  } catch {
    return '#'
  }
}

function toggleSidebar() {
  if (window.innerWidth < 1024) mobileSidebarOpen.value = false
  else sidebarCollapsed.value = !sidebarCollapsed.value
}

function handleSelectNav(id) {
  mobileSidebarOpen.value = false
  filters.value.is_favorite = id === 'favorites' ? 'true' : ''
  filters.value.link_kind = id === 'external' || id === 'module' ? id : ''
  filters.value.is_archived = id === 'archived' ? 'true' : 'false'
}

function selectCategory(cat) {
  filters.value.category = filters.value.category === cat ? '' : cat
}

function handleSelectFolder(folder) {
  mobileSidebarOpen.value = false
  filters.value.folder = filters.value.folder === folder ? '' : folder
}

function handleSelectTag(tag) {
  mobileSidebarOpen.value = false
  filters.value.tag = filters.value.tag === tag ? '' : tag
}

function resetFilters() {
  filters.value.search = ''
  filters.value.is_favorite = ''
  filters.value.category = ''
  filters.value.link_kind = ''
  filters.value.folder = ''
  filters.value.tag = ''
  filters.value.is_archived = 'false'
}

function openCreate() {
  editingItem.value = null
  formOpen.value = true
}

function openEdit(item) {
  editingItem.value = item
  formOpen.value = true
}

async function handleSave(payload) {
  try {
    if (editingItem.value) {
      await store.updateBookmark(editingItem.value.id ?? editingItem.value.pk, payload)
      toastNotify.success('تم التحديث', 'تم تحديث الإشارة المرجعية')
    } else {
      await store.createBookmark(payload)
      toastNotify.success('تمت الإضافة', 'تمت إضافة الإشارة المرجعية')
    }
    formOpen.value = false
    await Promise.allSettled([store.fetchBookmarks(), store.fetchFacets?.()])
  } catch (err) {
    toastNotify.error('فشل الحفظ', err?.message || 'تعذّر حفظ الإشارة المرجعية')
  }
}

async function handleDelete(item) {
  try {
    await store.deleteBookmark(item.id ?? item.pk)
    toastNotify.success('تم الحذف', 'تم حذف الإشارة المرجعية')
  } catch (err) {
    toastNotify.error('فشل الحذف', err?.message || 'تعذّر حذف الإشارة')
  }
}

async function handleToggleFavorite(item) {
  try {
    await store.toggleFavorite(item)
    toastNotify.info('المفضلة', item.is_favorite ? 'تمت الإزالة من المفضلة' : 'تمت الإضافة للمفضلة')
  } catch (err) {
    toastNotify.error('فشل التحديث', err?.message || 'تعذّر تحديث المفضلة')
  }
}

async function handleCopy(url) {
  try {
    await navigator.clipboard.writeText(url)
    toastNotify.success('تم النسخ', 'تم نسخ الرابط إلى الحافظة')
  } catch {
    toastNotify.error('تعذّر النسخ', 'تحقق من صلاحيات الحافظة في المتصفح')
  }
}

async function handleVisit(item) {
  const targetUrl = safeUrl(item.url)
  if (targetUrl !== '#') {
    window.open(
      targetUrl,
      item.open_in_new_tab === false ? '_self' : '_blank',
      'noopener,noreferrer',
    )
  }
  if (typeof store.recordVisit === 'function') {
    await store.recordVisit(item.id ?? item.pk).catch(() => {})
  }
}

async function handleOpenSimilar(item) {
  try {
    const data = await store.fetchSimilar?.(item.id ?? item.pk)
    similarPayload.value = data || { manual_alternatives: [], similar_bookmarks: [] }
    similarOpen.value = true
  } catch (err) {
    toastNotify.error('تعذّر الجلب', err?.message || 'تعذّر جلب الروابط المشابهة')
  }
}

function moveItem(index, delta) {
  const target = index + delta
  if (target < 0 || target >= orderedList.value.length) return
  const copy = [...orderedList.value]
  const [moved] = copy.splice(index, 1)
  copy.splice(target, 0, moved)
  orderedList.value = copy
}

async function toggleReorderMode() {
  if (!reorderMode.value) {
    reorderMode.value = true
    toastNotify.info('وضع الترتيب', 'استخدم أزرار الأسهم لتحريك البطاقات ثم اضغط حفظ الترتيب')
    return
  }
  try {
    const orderedIds = orderedList.value.map((x) => x.id ?? x.pk)
    await store.reorderBookmarks?.(orderedIds)
    reorderMode.value = false
    toastNotify.success('تم الحفظ', 'تم حفظ الترتيب الجديد')
  } catch (err) {
    toastNotify.error('فشل الترتيب', err?.message || 'تعذّر حفظ الترتيب')
  }
}

function changePage(page) {
  pagination.value.page = page
  store.fetchBookmarks().catch(() => {})
}
</script>

<style scoped>
:deep(.search-pill .p-inputtext) {
  border-radius: 9999px;
  background-color: #f3f4f6;
  border-color: transparent;
  padding-right: 2.5rem;
  padding-left: 1rem;
  height: 40px;
  font-size: 13.5px;
}

:deep(.search-pill .p-inputtext:focus) {
  background-color: #ffffff;
  border-color: #e5e7eb;
  box-shadow: 0 0 0 3px rgba(17, 24, 39, 0.05);
}

.no-scrollbar::-webkit-scrollbar {
  display: none;
}
.no-scrollbar {
  -ms-overflow-style: none;
  scrollbar-width: none;
}
</style>

<template>
  <section class="websites-bookmark" dir="rtl" aria-label="الإشارات المرجعية">
    <div class="websites-bookmark__toolbar">
      <label class="websites-bookmark__search">
        <span class="visually-hidden">ابحث في الإشارات المرجعية</span>
        <input v-model="filters.search" type="search" placeholder="ابحث بالعنوان أو الرابط..." />
      </label>

      <select v-model="filters.ordering" aria-label="ترتيب الإشارات">
        <option value="-created_at">الأحدث أولاً</option>
        <option value="created_at">الأقدم أولاً</option>
        <option value="title">العنوان: أ إلى ي</option>
        <option value="-title">العنوان: ي إلى أ</option>
      </select>

      <select v-model="filters.is_favorite" aria-label="فلترة المفضلة">
        <option value="">كل الإشارات</option>
        <option value="true">المفضلة فقط</option>
      </select>

      <button class="button button--primary" type="button" @click="openCreate">إضافة إشارة</button>
    </div>

    <p v-if="error" class="websites-bookmark__error" role="alert">
      {{ error }}
      <button type="button" @click="store.clearError()">إغلاق</button>
    </p>

    <div v-if="loading && !bookmarks.length" class="websites-bookmark__status" role="status">
      جارٍ تحميل الإشارات المرجعية...
    </div>

    <div v-else-if="!loading && !bookmarks.length" class="websites-bookmark__empty">
      <h3>لا توجد إشارات مرجعية</h3>
      <p>أضف موقعاً جديداً أو غيّر خيارات البحث والفلترة.</p>
      <button class="button button--primary" type="button" @click="openCreate">
        إضافة أول إشارة
      </button>
    </div>

    <div v-else class="websites-bookmark__grid" :aria-busy="loading">
      <article v-for="item in bookmarks" :key="item.id ?? item.pk" class="bookmark-card">
        <div class="bookmark-card__top">
          <div class="bookmark-card__favicon" aria-hidden="true">
            {{ getInitial(item.title || item.url) }}
          </div>

          <div class="bookmark-card__heading">
            <h3>{{ item.title || item.url }}</h3>
            <a :href="safeUrl(item.url)" target="_blank" rel="noopener noreferrer">
              {{ item.url }}
            </a>
          </div>
        </div>

        <p v-if="item.notes" class="bookmark-card__description">
          {{ item.notes }}
        </p>

        <div class="bookmark-card__meta">
          <span class="bookmark-card__chip">
            {{ linkKindLabel(item.link_kind) }}
          </span>

          <span v-if="item.is_favorite" class="bookmark-card__chip"> مفضلة </span>
        </div>

        <div class="bookmark-card__actions">
          <a
            class="button button--small"
            :href="safeUrl(item.url)"
            target="_blank"
            rel="noopener noreferrer"
          >
            فتح الرابط
          </a>

          <button class="button button--small" type="button" @click="copyUrl(item.url)">
            نسخ الرابط
          </button>

          <button
            class="button button--small"
            type="button"
            :aria-pressed="Boolean(item.is_favorite)"
            @click="runAction(() => store.toggleFavorite(item))"
          >
            {{ item.is_favorite ? 'إزالة من المفضلة' : 'إضافة للمفضلة' }}
          </button>

          <button class="button button--small" type="button" @click="openEdit(item)">تعديل</button>

          <button
            class="button button--small button--danger"
            type="button"
            @click="confirmDelete(item)"
          >
            حذف
          </button>
        </div>
      </article>
    </div>

    <nav
      v-if="pagination.count > pagination.pageSize"
      class="websites-bookmark__pagination"
      aria-label="صفحات الإشارات المرجعية"
    >
      <button
        class="button"
        type="button"
        :disabled="!pagination.previous || loading"
        @click="changePage(pagination.page - 1)"
      >
        السابق
      </button>

      <span>صفحة {{ pagination.page }}</span>

      <button
        class="button"
        type="button"
        :disabled="!pagination.next || loading"
        @click="changePage(pagination.page + 1)"
      >
        التالي
      </button>
    </nav>

    <div v-if="formOpen" class="bookmark-modal" role="presentation" @click.self="closeForm">
      <section
        class="bookmark-modal__panel"
        role="dialog"
        aria-modal="true"
        aria-labelledby="bookmark-form-title"
      >
        <h2 id="bookmark-form-title">
          {{ editingId !== null ? 'تعديل الإشارة المرجعية' : 'إضافة إشارة مرجعية' }}
        </h2>

        <form class="bookmark-form" @submit.prevent="saveBookmark">
          <label>
            العنوان
            <input v-model.trim="form.title" type="text" maxlength="160" />
          </label>

          <label>
            نوع الرابط
            <select v-model="form.link_kind" required>
              <option value="external">رابط خارجي</option>
              <option value="module">وحدة داخلية</option>
            </select>
          </label>

          <label>
            الرابط
            <input
              v-model.trim="form.url"
              :type="form.link_kind === 'external' ? 'url' : 'text'"
              required
              :placeholder="form.link_kind === 'external' ? 'https://example.com' : '/مسار-الوحدة'"
            />
          </label>

          <label>
            ملاحظات
            <textarea v-model.trim="form.notes" rows="3" />
          </label>

          <label class="bookmark-form__checkbox">
            <input v-model="form.is_favorite" type="checkbox" />
            مفضلة
          </label>

          <p v-if="formError" class="websites-bookmark__error" role="alert">
            {{ formError }}
          </p>

          <div class="bookmark-form__actions">
            <button class="button" type="button" :disabled="submitting" @click="closeForm">
              إلغاء
            </button>

            <button class="button button--primary" type="submit" :disabled="submitting">
              {{ submitting ? 'جارٍ الحفظ...' : 'حفظ' }}
            </button>
          </div>
        </form>
      </section>
    </div>
  </section>
</template>

<script setup>
import { onBeforeUnmount, reactive, ref, watch } from 'vue'
import { storeToRefs } from 'pinia'
import { useWebsitesBookmarkStore } from '@/stores/websites_bookmark/websites_bookmark'

const store = useWebsitesBookmarkStore()
const { bookmarks, loading, submitting, error, filters, pagination } = storeToRefs(store)

const formOpen = ref(false)
const editingId = ref(null)
const formError = ref('')

const form = reactive({
  title: '',
  url: '',
  link_kind: 'external',
  notes: '',
  is_favorite: false,
})

let debounceTimer

watch(
  () => [filters.value.search, filters.value.ordering, filters.value.is_favorite],
  () => {
    window.clearTimeout(debounceTimer)
    pagination.value.page = 1

    debounceTimer = window.setTimeout(() => {
      store.fetchBookmarks().catch(() => {})
    }, 250)
  },
)

onBeforeUnmount(() => {
  window.clearTimeout(debounceTimer)
})

function getInitial(value = '') {
  return String(value).trim().charAt(0).toUpperCase() || '؟'
}

function safeUrl(value) {
  if (!value) return '#'

  try {
    const url = new URL(value, window.location.origin)

    if (url.protocol === 'http:' || url.protocol === 'https:') {
      return url.href
    }

    return '#'
  } catch {
    return '#'
  }
}

function linkKindLabel(value) {
  return value === 'module' ? 'وحدة داخلية' : 'رابط خارجي'
}

async function copyUrl(url) {
  try {
    await navigator.clipboard.writeText(url)
  } catch {
    store.error = 'تعذّر نسخ الرابط. تحقق من أذونات الحافظة في المتصفح.'
  }
}

function resetForm() {
  Object.assign(form, {
    title: '',
    url: '',
    link_kind: 'external',
    notes: '',
    is_favorite: false,
  })

  formError.value = ''
}

function openCreate() {
  editingId.value = null
  resetForm()
  formOpen.value = true
}

function openEdit(item) {
  editingId.value = item.id ?? item.pk

  Object.assign(form, {
    title: item.title || '',
    url: item.url || '',
    link_kind: item.link_kind || 'external',
    notes: item.notes || '',
    is_favorite: Boolean(item.is_favorite),
  })

  formError.value = ''
  formOpen.value = true
}

function closeForm() {
  formOpen.value = false
  formError.value = ''
}

async function saveBookmark() {
  formError.value = ''

  const payload = {
    title: form.title.trim() || form.url.trim(),
    url: form.url.trim(),
    link_kind: form.link_kind,
    notes: form.notes.trim(),
    is_favorite: form.is_favorite,
  }

  try {
    if (editingId.value !== null) {
      await store.updateBookmark(editingId.value, payload)
    } else {
      await store.createBookmark(payload)
    }

    closeForm()
    await store.fetchBookmarks()
  } catch (err) {
    formError.value = err.message || 'تعذّر حفظ الإشارة المرجعية.'
  }
}

async function confirmDelete(item) {
  const label = item.title || item.url

  if (!window.confirm(`هل تريد حذف "${label}"؟`)) return

  try {
    await store.deleteBookmark(item.id ?? item.pk)
  } catch {
    // يعرض المتجر رسالة الخطأ في store.error.
  }
}

async function runAction(action) {
  try {
    await action()
  } catch {
    // يعرض المتجر رسالة الخطأ في store.error.
  }
}

function changePage(page) {
  pagination.value.page = page
  store.fetchBookmarks().catch(() => {})
}
</script>

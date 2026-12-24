<!-- src/components/websites_bookmark/BookmarkCard.vue -->
<template>
  <article
    class="group flex flex-col bg-white border border-[#ECEEF2] rounded-[20px] overflow-hidden hover:border-[#D1D5DB] hover:shadow-[0_10px_28px_-12px_rgba(17,24,39,0.16)] transition-all duration-150 h-full"
  >
    <!-- Media Preview -->
    <div class="relative aspect-[16/10] w-full overflow-hidden bg-[#F3F4F6]">
      <img
        v-if="item.favicon_url || item.thumbnail"
        :src="item.favicon_url || item.thumbnail"
        :alt="item.title || item.url"
        class="w-full h-full object-cover transition-transform duration-200 group-hover:scale-[1.02]"
      />
      <div
        v-else
        class="w-full h-full flex flex-col items-center justify-center gap-1.5 px-4"
        :style="bannerStyle"
      >
        <span class="text-4xl font-bold tracking-tight">{{ initial }}</span>
        <span class="font-mono text-[11px] opacity-75 truncate max-w-full" dir="ltr">
          {{ domain }}
        </span>
      </div>

      <!-- Hover Floating Actions (clean circular pills like reference) -->
      <div
        class="absolute top-3 left-3 flex items-center gap-1.5 opacity-0 group-hover:opacity-100 focus-within:opacity-100 transition-opacity duration-150"
      >
        <button
          type="button"
          title="فتح وتسجيل زيارة"
          class="w-9 h-9 rounded-full bg-white/95 text-[#111827] shadow-sm flex items-center justify-center hover:bg-white"
          @click="$emit('visit', item)"
        >
          <i class="pi pi-external-link text-xs" aria-hidden="true"></i>
        </button>
        <button
          type="button"
          title="نسخ الرابط"
          class="w-9 h-9 rounded-full bg-white/95 text-[#111827] shadow-sm flex items-center justify-center hover:bg-white"
          @click="$emit('copy', item.url)"
        >
          <i class="pi pi-copy text-xs" aria-hidden="true"></i>
        </button>
        <button
          type="button"
          title="روابط مشابهة وبدائل"
          class="w-9 h-9 rounded-full bg-white/95 text-[#111827] shadow-sm flex items-center justify-center hover:bg-white"
          @click="$emit('similar', item)"
        >
          <i class="pi pi-sitemap text-xs" aria-hidden="true"></i>
        </button>
        <button
          type="button"
          :title="item.is_favorite ? 'إزالة من المفضلة' : 'إضافة للمفضلة'"
          class="w-9 h-9 rounded-full bg-white/95 shadow-sm flex items-center justify-center hover:bg-white"
          :class="item.is_favorite ? 'text-[#D97706]' : 'text-[#111827]'"
          @click="$emit('toggle-favorite', item)"
        >
          <i
            :class="[item.is_favorite ? 'pi pi-star-fill' : 'pi pi-star', 'text-xs']"
            aria-hidden="true"
          ></i>
        </button>
        <button
          type="button"
          title="تعديل"
          class="w-9 h-9 rounded-full bg-white/95 text-[#111827] shadow-sm flex items-center justify-center hover:bg-white"
          @click="$emit('edit', item)"
        >
          <i class="pi pi-pencil text-xs" aria-hidden="true"></i>
        </button>
        <button
          type="button"
          title="حذف"
          class="w-9 h-9 rounded-full bg-white/95 text-[#DC2626] shadow-sm flex items-center justify-center hover:bg-[#FEF2F2]"
          @click="$emit('delete', item)"
        >
          <i class="pi pi-trash text-xs" aria-hidden="true"></i>
        </button>
      </div>

      <!-- Reorder Controls -->
      <div v-if="reorderMode" class="absolute bottom-2.5 right-2.5 flex items-center gap-1">
        <button
          type="button"
          class="w-7 h-7 rounded-lg bg-white/95 border border-[#D1D5DB] text-[#111827]"
          aria-label="تحريك لأعلى"
          @click="$emit('move-up', index)"
        >
          <i class="pi pi-arrow-up text-[11px]" aria-hidden="true"></i>
        </button>
        <button
          type="button"
          class="w-7 h-7 rounded-lg bg-white/95 border border-[#D1D5DB] text-[#111827]"
          aria-label="تحريك لأسفل"
          @click="$emit('move-down', index)"
        >
          <i class="pi pi-arrow-down text-[11px]" aria-hidden="true"></i>
        </button>
      </div>
    </div>

    <!-- Body matching reference hierarchy -->
    <div class="px-4 py-3.5 flex flex-col gap-1.5 flex-1">
      <div class="flex items-center justify-between gap-2 text-[11.5px] text-[#9CA3AF]">
        <span class="font-mono truncate" dir="ltr">{{ domain }}</span>
        <span class="tabular-nums shrink-0">{{ formattedDate }}</span>
      </div>

      <h2 class="text-[14.5px] font-semibold text-[#111827] line-clamp-1 leading-snug">
        {{ item.title || item.url }}
      </h2>

      <p v-if="item.notes" class="text-[12.5px] text-[#6B7280] line-clamp-2 leading-relaxed">
        {{ item.notes }}
      </p>

      <footer
        class="mt-auto pt-2 flex items-center justify-between gap-2 text-[11.5px] text-[#6B7280]"
      >
        <span class="inline-flex items-center gap-1.5 truncate">
          <i class="pi pi-tag text-[10px] text-[#9CA3AF]" aria-hidden="true"></i>
          <span class="truncate">{{ metaLabel }}</span>
        </span>
        <span class="tabular-nums shrink-0 text-[#9CA3AF]">{{ item.visit_count ?? 0 }} زيارة</span>
      </footer>
    </div>
  </article>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  item: { type: Object, required: true },
  index: { type: Number, default: 0 },
  reorderMode: Boolean,
})

defineEmits([
  'visit',
  'copy',
  'similar',
  'toggle-favorite',
  'edit',
  'delete',
  'move-up',
  'move-down',
])

const palettes = [
  { backgroundColor: '#EEF2FF', color: '#3730A3' },
  { backgroundColor: '#ECFDF5', color: '#065F46' },
  { backgroundColor: '#F5F3FF', color: '#5B21B6' },
  { backgroundColor: '#FFFBEB', color: '#92400E' },
  { backgroundColor: '#FDF2F8', color: '#9D174D' },
]

const bannerStyle = computed(() => {
  if (props.item.dot_color) {
    return { backgroundColor: '#F9FAFB', color: props.item.dot_color }
  }
  return palettes[props.index % palettes.length]
})

const initial = computed(() =>
  (props.item.title || props.item.url || '؟').trim().charAt(0).toUpperCase(),
)

const domain = computed(() => {
  try {
    const u = props.item.url
    if (u?.startsWith('http://') || u?.startsWith('https://')) {
      return new URL(u).hostname.replace(/^www\./, '')
    }
    return u || ''
  } catch {
    return props.item.url || ''
  }
})

const metaLabel = computed(() => {
  if (Array.isArray(props.item.tags) && props.item.tags.length) {
    return props.item.tags.slice(0, 2).join(', ')
  }
  return (
    props.item.category ||
    props.item.folder ||
    (props.item.link_kind === 'module' ? 'وحدة داخلية' : 'خارجي')
  )
})

const formattedDate = computed(() => {
  const raw = props.item.created_at
  if (!raw) return ''
  const d = new Date(raw)
  if (Number.isNaN(d.getTime())) return ''
  return d.toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' })
})
</script>

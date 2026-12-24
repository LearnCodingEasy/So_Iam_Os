<!-- src/components/websites_bookmark/BookmarkList.vue -->
<template>
  <section class="flex flex-col gap-3" aria-label="قائمة الإشارات المرجعية">
    <article
      v-for="(item, idx) in items"
      :key="item.id ?? item.pk"
      class="flex flex-col sm:flex-row sm:items-center justify-between gap-4 p-4 bg-white border border-[#E2E8F0] rounded-2xl hover:border-[#CBD5E1] hover:shadow-xs transition-all duration-150"
    >
      <div class="flex items-center gap-4 min-w-0">
        <div
          class="w-20 aspect-video rounded-xl overflow-hidden border border-[#E2E8F0] shrink-0 flex items-center justify-center"
          :style="getBannerStyle(item, idx)"
        >
          <img
            v-if="item.favicon_url || item.thumbnail"
            :src="item.favicon_url || item.thumbnail"
            :alt="item.title || item.url"
            class="w-full h-full object-cover"
          />
          <span v-else class="text-[16px] font-bold">
            {{ getInitial(item) }}
          </span>
        </div>

        <div class="flex flex-col gap-1 min-w-0">
          <div class="flex items-center gap-2 flex-wrap">
            <h2 class="text-[15px] font-semibold text-[#0F172A] truncate">
              {{ item.title || item.url }}
            </h2>
            <span
              :class="[
                'text-[11px] font-medium px-2 py-0.5 rounded-full shrink-0',
                item.link_kind === 'module'
                  ? 'bg-[#DCFCE7] text-[#166534]'
                  : 'bg-[#EFF6FF] text-[#1D4ED8]',
              ]"
            >
              {{ item.link_kind === 'module' ? 'وحدة داخلية' : 'خارجي' }}
            </span>
            <span
              v-if="item.is_favorite"
              class="text-[11px] font-medium px-2 py-0.5 rounded-full bg-[#FEF3C7] text-[#92400E] shrink-0"
            >
              مفضلة
            </span>
          </div>

          <p v-if="item.notes" class="text-[12px] text-[#64748B] truncate">
            {{ item.notes }}
          </p>

          <div class="flex items-center gap-3 text-[11px] text-[#64748B] flex-wrap">
            <span class="font-mono truncate" dir="ltr">{{ item.url }}</span>
            <span v-if="item.category || item.folder">
              {{ item.category || item.folder }}
            </span>
            <span class="tabular-nums">{{ item.visit_count ?? 0 }} زيارة</span>
          </div>
        </div>
      </div>

      <div class="flex items-center gap-1 shrink-0">
        <Button
          icon="pi pi-external-link"
          text
          rounded
          size="small"
          aria-label="فتح الرابط"
          @click="$emit('visit', item)"
        />
        <Button
          icon="pi pi-copy"
          text
          rounded
          size="small"
          aria-label="نسخ الرابط"
          @click="$emit('copy', item.url)"
        />
        <Button
          icon="pi pi-sitemap"
          text
          rounded
          size="small"
          aria-label="روابط مشابهة وبدائل"
          @click="$emit('similar', item)"
        />
        <Button
          :icon="item.is_favorite ? 'pi pi-star-fill' : 'pi pi-star'"
          text
          rounded
          size="small"
          :class="item.is_favorite ? '!text-[#D97706]' : ''"
          :aria-pressed="Boolean(item.is_favorite)"
          :aria-label="item.is_favorite ? 'إزالة من المفضلة' : 'إضافة للمفضلة'"
          @click="$emit('toggle-favorite', item)"
        />
        <Button
          icon="pi pi-pencil"
          text
          rounded
          size="small"
          aria-label="تعديل"
          @click="$emit('edit', item)"
        />
        <Button
          icon="pi pi-trash"
          text
          rounded
          size="small"
          severity="danger"
          aria-label="حذف"
          @click="$emit('delete', item)"
        />
      </div>
    </article>
  </section>
</template>

<script setup>
import Button from 'primevue/button'

defineProps({
  items: { type: Array, default: () => [] },
})

defineEmits(['visit', 'copy', 'similar', 'toggle-favorite', 'edit', 'delete'])

const palettes = [
  { backgroundColor: '#EFF6FF', color: '#1D4ED8' },
  { backgroundColor: '#ECFDF5', color: '#047857' },
  { backgroundColor: '#F3E8FF', color: '#6D28D9' },
  { backgroundColor: '#FEF3C7', color: '#92400E' },
  { backgroundColor: '#FCE7F3', color: '#BE185D' },
]

function getBannerStyle(item, index) {
  if (item?.dot_color) {
    return { backgroundColor: '#F8FAFC', color: item.dot_color }
  }
  return palettes[index % palettes.length]
}

function getInitial(item) {
  const raw = item?.title || item?.url || '؟'
  return String(raw).trim().charAt(0).toUpperCase() || '؟'
}
</script>

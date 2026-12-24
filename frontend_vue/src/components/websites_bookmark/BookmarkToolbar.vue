<!-- src/components/websites_bookmark/BookmarkToolbar.vue -->
<template>
  <header
    class="sticky top-0 z-20 bg-white/95 backdrop-blur border-b border-[#ECEEF2] px-5 py-3 flex items-center justify-between gap-4"
  >
    <div class="flex items-center gap-2 shrink-0">
      <button
        v-if="sidebarCollapsed"
        type="button"
        class="hidden lg:flex w-9 h-9 rounded-xl text-[#4B5563] hover:bg-[#F3F4F6] items-center justify-center"
        aria-label="إظهار القائمة"
        @click="$emit('open-desktop-sidebar')"
      >
        <i class="pi pi-bars text-sm" aria-hidden="true"></i>
      </button>
      <button
        type="button"
        class="lg:hidden w-9 h-9 rounded-xl text-[#4B5563] hover:bg-[#F3F4F6] flex items-center justify-center"
        aria-label="فتح القائمة"
        @click="$emit('open-mobile-sidebar')"
      >
        <i class="pi pi-bars text-sm" aria-hidden="true"></i>
      </button>
    </div>

    <!-- Centered Search Pill like reference -->
    <div class="flex-1 max-w-[560px] mx-auto">
      <IconField class="w-full search-pill">
        <InputIcon class="pi pi-search text-[#9CA3AF]" />
        <InputText
          :model-value="search"
          placeholder="ابحث في كل شيء..."
          class="w-full"
          @update:model-value="$emit('update:search', $event)"
        />
      </IconField>
    </div>

    <!-- Right Controls -->
    <div class="flex items-center gap-1.5 shrink-0">
      <Select
        :model-value="isFavorite"
        :options="favoriteOptions"
        option-label="label"
        option-value="value"
        class="hidden sm:flex w-32 !rounded-xl !border-[#ECEEF2] !text-[12.5px]"
        @update:model-value="$emit('update:isFavorite', $event)"
      />

      <Select
        :model-value="ordering"
        :options="orderingOptions"
        option-label="label"
        option-value="value"
        class="hidden md:flex w-36 !rounded-xl !border-[#ECEEF2] !text-[12.5px]"
        @update:model-value="$emit('update:ordering', $event)"
      />

      <button
        type="button"
        :title="reorderMode ? 'حفظ الترتيب' : 'إعادة ترتيب'"
        @click="$emit('toggle-reorder')"
        :class="[
          'w-9 h-9 rounded-xl flex items-center justify-center transition-colors',
          reorderMode ? 'bg-[#DCFCE7] text-[#166534]' : 'text-[#4B5563] hover:bg-[#F3F4F6]',
        ]"
      >
        <i
          :class="[reorderMode ? 'pi pi-check' : 'pi pi-sort-alt', 'text-sm']"
          aria-hidden="true"
        ></i>
      </button>

      <div class="inline-flex items-center rounded-xl bg-[#F3F4F6] p-0.5">
        <button
          type="button"
          aria-label="عرض شبكي"
          :class="[
            'w-8 h-8 rounded-[10px] flex items-center justify-center transition-colors',
            viewMode === 'grid' ? 'bg-white text-[#111827] shadow-2xs' : 'text-[#6B7280]',
          ]"
          @click="$emit('update:viewMode', 'grid')"
        >
          <i class="pi pi-th-large text-xs" aria-hidden="true"></i>
        </button>
        <button
          type="button"
          aria-label="عرض قائمة"
          :class="[
            'w-8 h-8 rounded-[10px] flex items-center justify-center transition-colors',
            viewMode === 'list' ? 'bg-white text-[#111827] shadow-2xs' : 'text-[#6B7280]',
          ]"
          @click="$emit('update:viewMode', 'list')"
        >
          <i class="pi pi-list text-xs" aria-hidden="true"></i>
        </button>
      </div>

      <button
        type="button"
        class="h-9 px-3.5 rounded-xl bg-[#111827] hover:bg-[#1F2937] text-white text-[13px] font-medium inline-flex items-center gap-1.5 transition-colors"
        @click="$emit('create')"
      >
        <i class="pi pi-plus text-xs" aria-hidden="true"></i>
        <span class="hidden sm:inline">إضافة</span>
      </button>
    </div>
  </header>
</template>

<script setup>
import IconField from 'primevue/iconfield'
import InputIcon from 'primevue/inputicon'
import InputText from 'primevue/inputtext'
import Select from 'primevue/select'

defineProps({
  search: { type: String, default: '' },
  isFavorite: { type: String, default: '' },
  ordering: { type: String, default: 'sort_order' },
  viewMode: { type: String, default: 'grid' },
  sidebarCollapsed: Boolean,
  reorderMode: Boolean,
})

defineEmits([
  'update:search',
  'update:isFavorite',
  'update:ordering',
  'update:viewMode',
  'open-desktop-sidebar',
  'open-mobile-sidebar',
  'toggle-reorder',
  'create',
])

const favoriteOptions = [
  { label: 'الكل', value: '' },
  { label: 'المفضلة', value: 'true' },
]

const orderingOptions = [
  { label: 'الترتيب اليدوي', value: 'sort_order' },
  { label: 'الأحدث', value: '-created_at' },
  { label: 'الأكثر زيارة', value: '-visit_count' },
  { label: 'أ - ي', value: 'title' },
]
</script>

<!-- src/components/websites_bookmark/BookmarkSidebar.vue -->
<template>
  <aside
    v-show="!collapsed || mobileOpen"
    :class="[
      'w-[264px] shrink-0 bg-white border-l border-[#ECEEF2] flex flex-col justify-between min-h-screen z-40 transition-all duration-150 select-none',
      mobileOpen ? 'fixed top-0 right-0 bottom-0 shadow-2xl' : 'hidden lg:flex',
    ]"
    aria-label="القائمة الجانبية للإشارات"
  >
    <div class="flex flex-col gap-5 p-3.5 overflow-y-auto no-scrollbar">
      <!-- Top Bar -->
      <div class="flex items-center justify-between px-1.5 pt-0.5">
        <div class="flex items-center gap-2.5">
          <div class="w-8 h-8 rounded-xl bg-[#111827] text-white flex items-center justify-center">
            <i class="pi pi-bookmark-fill text-xs" aria-hidden="true"></i>
          </div>
          <span class="text-[15px] font-bold text-[#111827] tracking-tight">Bookmarks</span>
        </div>

        <button
          type="button"
          class="w-8 h-8 rounded-lg text-[#6B7280] hover:text-[#111827] hover:bg-[#F3F4F6] flex items-center justify-center transition-colors"
          aria-label="طي القائمة"
          @click="$emit('toggle-collapse')"
        >
          <i class="pi pi-table text-sm" aria-hidden="true"></i>
        </button>
      </div>

      <!-- Primary Nav -->
      <nav class="flex flex-col gap-0.5" aria-label="فلاتر سريعة">
        <button
          v-for="item in navItems"
          :key="item.id"
          type="button"
          @click="$emit('select-nav', item.id)"
          :class="[
            'w-full flex items-center justify-between px-3 py-2 rounded-xl text-[13.5px] transition-colors',
            activeNav === item.id
              ? 'bg-[#F3F4F6] text-[#111827] font-semibold'
              : 'text-[#4B5563] hover:bg-[#F9FAFB] hover:text-[#111827]',
          ]"
        >
          <span class="flex items-center gap-2.5 truncate">
            <i
              :class="[
                item.icon,
                'text-[13px]',
                activeNav === item.id ? 'text-[#111827]' : 'text-[#6B7280]',
              ]"
              aria-hidden="true"
            ></i>
            <span class="truncate">{{ item.label }}</span>
          </span>
          <span v-if="item.count !== null" class="text-[12px] tabular-nums text-[#9CA3AF]">
            {{ item.count }}
          </span>
        </button>
      </nav>

      <!-- Folders (Boards style) -->
      <div v-if="folders.length" class="flex flex-col gap-1">
        <span class="px-3 text-[12px] font-medium text-[#9CA3AF]">المجلدات</span>
        <button
          v-for="(folder, idx) in folders"
          :key="folder.name"
          type="button"
          @click="$emit('select-folder', folder.name)"
          :class="[
            'w-full flex items-center justify-between px-3 py-1.5 rounded-xl text-[13px] transition-colors',
            selectedFolder === folder.name
              ? 'bg-[#F3F4F6] text-[#111827] font-semibold'
              : 'text-[#4B5563] hover:bg-[#F9FAFB] hover:text-[#111827]',
          ]"
        >
          <span class="flex items-center gap-2.5 truncate">
            <span
              class="w-3.5 h-3.5 rounded-[4px] shrink-0"
              :style="{ backgroundColor: folderColors[idx % folderColors.length] }"
              aria-hidden="true"
            ></span>
            <span class="truncate">{{ folder.name }}</span>
          </span>
          <span class="text-[12px] tabular-nums text-[#9CA3AF]">{{ folder.count }}</span>
        </button>
      </div>

      <!-- Tags -->
      <div v-if="tags.length" class="flex flex-col gap-2">
        <span class="px-3 text-[12px] font-medium text-[#9CA3AF]">الوسوم</span>
        <div class="flex flex-wrap gap-1.5 px-2">
          <button
            v-for="tag in tags"
            :key="tag.name"
            type="button"
            @click="$emit('select-tag', tag.name)"
            :class="[
              'px-2.5 py-1 rounded-full text-[11.5px] transition-colors',
              selectedTag === tag.name
                ? 'bg-[#111827] text-white font-medium'
                : 'bg-[#F3F4F6] text-[#4B5563] hover:bg-[#E5E7EB]',
            ]"
          >
            #{{ tag.name }}
          </button>
        </div>
      </div>
    </div>

    <!-- Bottom Summary -->
    <div class="p-3.5 border-t border-[#ECEEF2]">
      <div class="flex items-center justify-between px-2.5 py-2 rounded-xl hover:bg-[#F9FAFB]">
        <div class="flex items-center gap-2.5 min-w-0">
          <div
            class="w-8 h-8 rounded-full bg-[#EEF2FF] text-[#4338CA] text-[12px] font-bold flex items-center justify-center shrink-0"
          >
            OS
          </div>
          <div class="flex flex-col min-w-0">
            <span class="text-[13px] font-semibold text-[#111827] truncate">
              {{ totalCount }} إشارة
            </span>
            <span class="text-[11px] text-[#6B7280] tabular-nums">
              {{ favoritesCount }} في المفضلة
            </span>
          </div>
        </div>
        <i class="pi pi-chevron-down text-xs text-[#9CA3AF]" aria-hidden="true"></i>
      </div>
    </div>
  </aside>
</template>

<script setup>
defineProps({
  collapsed: Boolean,
  mobileOpen: Boolean,
  navItems: { type: Array, required: true },
  activeNav: { type: String, default: 'all' },
  folders: { type: Array, default: () => [] },
  tags: { type: Array, default: () => [] },
  selectedFolder: { type: String, default: '' },
  selectedTag: { type: String, default: '' },
  totalCount: { type: Number, default: 0 },
  favoritesCount: { type: Number, default: 0 },
})

defineEmits(['toggle-collapse', 'select-nav', 'select-folder', 'select-tag'])

const folderColors = [
  '#3B82F6',
  '#10B981',
  '#6366F1',
  '#F59E0B',
  '#EC4899',
  '#8B5CF6',
  '#06B6D4',
  '#EF4444',
]
</script>

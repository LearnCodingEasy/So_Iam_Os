<template>
  <div class="websites-bookmark min-h-screen flex bg-white text-[#111827]" dir="rtl">
    <!-- Mobile Sidebar Overlay -->
    <div
      v-if="mobileSidebarOpen"
      @click="mobileSidebarOpen = false"
      class="fixed inset-0 bg-[#111827]/40 z-30 lg:hidden"
      aria-hidden="true"
    ></div>

    <!-- Right Sidebar (260px fixed on desktop, collapsible) -->
    <aside
      v-show="!sidebarCollapsed || mobileSidebarOpen"
      :class="[
        'w-[260px] shrink-0 bg-[#F9FAFB] border-l border-[#E5E7EB] flex flex-col justify-between min-h-screen z-40 transition-transform duration-150 ease-out',
        mobileSidebarOpen ? 'fixed top-0 right-0 bottom-0 shadow-xl' : 'hidden lg:flex',
      ]"
      aria-label="القائمة الجانبية"
    >
      <div class="flex flex-col gap-4 p-4">
        <!-- Top Brand Logo & Collapse Button -->
        <div class="flex items-center justify-between gap-2 px-1">
          <div class="flex items-center gap-2">
            <div
              class="w-8 h-8 rounded-lg bg-[#111827] text-white flex items-center justify-center shrink-0"
            >
              <i class="pi pi-bookmark-fill text-xs" aria-hidden="true"></i>
            </div>
            <div class="flex flex-col">
              <span class="text-[15px] font-semibold text-[#111827] leading-tight">
                الإشارات المرجعية
              </span>
              <span class="text-[11px] text-[#6B7280]">مكتبتك على الويب</span>
            </div>
          </div>

          <Button
            icon="pi pi-bars"
            text
            rounded
            size="small"
            aria-label="طي القائمة الجانبية"
            class="!text-[#6B7280] hover:!text-[#111827]"
            @click="toggleSidebar"
          />
        </div>

        <!-- Primary Filter Navigation -->
        <nav class="flex flex-col gap-1" aria-label="تصفية الإشارات">
          <button
            v-for="nav in primaryFilters"
            :key="nav.id"
            type="button"
            @click="selectPrimaryFilter(nav.id)"
            :class="[
              'w-full flex items-center justify-between gap-2 px-3 py-2 rounded-lg text-right transition-colors duration-150',
              isPrimaryFilterActive(nav.id)
                ? 'bg-white text-[#111827] border border-[#E5E7EB] shadow-sm font-medium'
                : 'text-[#4B5563] hover:bg-[#F3F4F6] border border-transparent',
            ]"
          >
            <span class="flex items-center gap-2 min-w-0">
              <i
                :class="[
                  nav.icon,
                  'text-xs',
                  isPrimaryFilterActive(nav.id) ? 'text-[#111827]' : 'text-[#6B7280]',
                ]"
                aria-hidden="true"
              ></i>
              <span class="text-[13px] truncate">{{ nav.label }}</span>
            </span>

            <span
              v-if="nav.count !== null"
              class="text-[12px] tabular-nums px-2 py-0.5 rounded-full bg-[#F3F4F6] text-[#4B5563]"
            >
              {{ nav.count }}
            </span>
          </button>
        </nav>

        <!-- Divider -->
        <hr class="border-[#E5E7EB] my-1" />

        <!-- Categories Section (from store.stats.categories) -->
        <div class="flex flex-col gap-2">
          <div class="flex items-center justify-between px-3">
            <span class="text-[12px] font-medium text-[#6B7280]">التصنيفات المعروضة</span>
            <span class="text-[12px] tabular-nums text-[#6B7280]">
              {{ categoryList.length }}
            </span>
          </div>

          <div v-if="categoryList.length" class="flex flex-col gap-1">
            <button
              v-for="(cat, index) in categoryList"
              :key="cat.name"
              type="button"
              @click="selectCategory(cat.name)"
              :class="[
                'w-full flex items-center justify-between gap-2 px-3 py-2 rounded-lg text-right transition-colors duration-150',
                selectedCategory === cat.name
                  ? 'bg-white text-[#111827] border border-[#E5E7EB] shadow-sm font-medium'
                  : 'text-[#4B5563] hover:bg-[#F3F4F6] border border-transparent',
              ]"
            >
              <span class="flex items-center gap-2 min-w-0">
                <span
                  class="w-4 h-4 rounded flex items-center justify-center shrink-0"
                  :style="getCategoryBadgeStyle(index)"
                  aria-hidden="true"
                >
                  <i class="pi pi-folder text-[10px]"></i>
                </span>
                <span class="text-[13px] truncate">{{ cat.name }}</span>
              </span>

              <span v-if="cat.count !== null" class="text-[12px] tabular-nums text-[#6B7280]">
                {{ cat.count }}
              </span>
            </button>
          </div>

          <p v-else class="px-3 text-[12px] text-[#6B7280]">لا توجد تصنيفات متاحة حالياً</p>
        </div>
      </div>

      <!-- Bottom Quick Stats Summary -->
      <div class="p-4 border-t border-[#E5E7EB]">
        <div class="grid grid-cols-2 gap-2 p-2.5 rounded-lg bg-white border border-[#E5E7EB]">
          <div class="flex flex-col">
            <span class="text-[11px] text-[#6B7280]">الإجمالي</span>
            <strong class="text-[14px] font-bold text-[#111827] tabular-nums">
              {{ stats?.total ?? pagination.count ?? bookmarks.length }}
            </strong>
          </div>
          <div class="flex flex-col">
            <span class="text-[11px] text-[#6B7280]">المفضلة</span>
            <strong class="text-[14px] font-bold text-[#111827] tabular-nums">
              {{ stats?.favorites ?? 0 }}
            </strong>
          </div>
        </div>
      </div>
    </aside>

    <!-- Main Workspace Column -->
    <div class="flex-1 flex flex-col min-w-0 min-h-screen bg-white">
      <!-- Top Header Bar -->
      <header
        class="sticky top-0 z-20 bg-white border-b border-[#E5E7EB] px-6 py-3 flex flex-wrap items-center justify-between gap-4"
      >
        <!-- Right-aligned Search & Sidebar Toggle -->
        <div class="flex items-center gap-3 flex-1 min-w-[240px] max-w-md">
          <Button
            v-if="sidebarCollapsed"
            icon="pi pi-bars"
            text
            rounded
            aria-label="إظهار القائمة الجانبية"
            class="hidden lg:inline-flex !text-[#6B7280] hover:!text-[#111827]"
            @click="sidebarCollapsed = false"
          />
          <Button
            icon="pi pi-bars"
            text
            rounded
            aria-label="فتح القائمة"
            class="lg:hidden !text-[#6B7280] hover:!text-[#111827]"
            @click="mobileSidebarOpen = true"
          />

          <IconField class="w-full search-pill">
            <InputIcon class="pi pi-search text-[#6B7280]" />
            <InputText
              v-model="filters.search"
              placeholder="ابحث بالعنوان أو الرابط..."
              class="w-full"
              aria-label="ابحث في الإشارات المرجعية"
            />
          </IconField>
        </div>

        <!-- Left-aligned Action Controls -->
        <div class="flex flex-wrap items-center gap-2">
          <!-- Favorite Filter Select -->
          <Select
            v-model="filters.is_favorite"
            :options="favoriteFilterOptions"
            option-label="label"
            option-value="value"
            class="w-36"
            aria-label="فلترة المفضلة"
          />

          <!-- Ordering Select -->
          <Select
            v-model="filters.ordering"
            :options="orderingOptions"
            option-label="label"
            option-value="value"
            class="w-40"
            aria-label="ترتيب الإشارات"
          />

          <!-- View Mode Toggle -->
          <div
            class="inline-flex items-center rounded-lg border border-[#E5E7EB] bg-[#F9FAFB] p-1 gap-1"
            role="group"
            aria-label="طريقة العرض"
          >
            <button
              type="button"
              @click="viewMode = 'grid'"
              aria-label="عرض شبكي"
              :class="[
                'w-7 h-7 rounded flex items-center justify-center transition-colors duration-150',
                viewMode === 'grid'
                  ? 'bg-white text-[#111827] shadow-sm'
                  : 'text-[#6B7280] hover:text-[#111827]',
              ]"
            >
              <i class="pi pi-th-large text-xs" aria-hidden="true"></i>
            </button>
            <button
              type="button"
              @click="viewMode = 'list'"
              aria-label="عرض قائمة"
              :class="[
                'w-7 h-7 rounded flex items-center justify-center transition-colors duration-150',
                viewMode === 'list'
                  ? 'bg-white text-[#111827] shadow-sm'
                  : 'text-[#6B7280] hover:text-[#111827]',
              ]"
            >
              <i class="pi pi-list text-xs" aria-hidden="true"></i>
            </button>
          </div>

          <!-- Primary CTA Button -->
          <Button
            label="إضافة إشارة"
            icon="pi pi-plus"
            class="p-button-primary-dark px-4 py-2"
            @click="openCreate"
          />
        </div>
      </header>

      <!-- Main Content Area -->
      <main class="flex-1 px-6 py-6 flex flex-col gap-6 max-w-[1440px] w-full mx-auto">
        <!-- Error Alert Banner -->
        <div
          v-if="error"
          role="alert"
          class="flex items-center justify-between gap-3 px-4 py-3 rounded-lg bg-[#FEE2E2] text-[#991B1B] border border-[#FECACA] text-[13px]"
        >
          <div class="flex items-center gap-2">
            <i class="pi pi-exclamation-circle" aria-hidden="true"></i>
            <span>{{ error }}</span>
          </div>
          <Button
            label="إغلاق"
            text
            size="small"
            class="!text-[#991B1B]"
            @click="store.clearError()"
          />
        </div>

        <!-- Page Header & Horizontal Category Pills -->
        <section class="flex flex-col gap-4">
          <div class="flex items-center justify-between gap-3">
            <div class="flex items-center gap-3">
              <h1 class="text-[22px] font-bold text-[#111827] leading-8">
                {{ currentSectionTitle }}
              </h1>
              <span
                class="text-[12px] font-medium tabular-nums px-3 py-1 rounded-full bg-[#F3F4F6] text-[#4B5563]"
              >
                {{ displayedBookmarks.length }}
              </span>
            </div>

            <!-- Copy Feedback Toast Pill -->
            <div
              v-if="copiedUrl"
              role="status"
              class="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-[#D1FAE5] text-[#065F46] text-[12px] font-medium"
            >
              <i class="pi pi-check text-xs" aria-hidden="true"></i>
              <span>تم نسخ الرابط</span>
            </div>
          </div>

          <!-- Horizontal Scrollable Category Chips -->
          <div
            v-if="categoryList.length"
            class="flex items-center gap-2 overflow-x-auto no-scrollbar pb-1"
            role="tablist"
            aria-label="تصنيفات سريعة"
          >
            <button
              type="button"
              @click="selectCategory(null)"
              :class="[
                'shrink-0 px-4 py-1.5 rounded-full text-[13px] font-medium transition-colors duration-150',
                !selectedCategory
                  ? 'bg-[#111827] text-white'
                  : 'bg-[#F3F4F6] text-[#4B5563] hover:bg-[#E5E7EB]',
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
                'shrink-0 px-4 py-1.5 rounded-full text-[13px] font-medium transition-colors duration-150',
                selectedCategory === cat.name
                  ? 'bg-[#111827] text-white'
                  : 'bg-[#F3F4F6] text-[#4B5563] hover:bg-[#E5E7EB]',
              ]"
            >
              {{ cat.name }}
            </button>
          </div>
        </section>

        <!-- Loading State -->
        <section
          v-if="loading && !bookmarks.length"
          role="status"
          class="flex flex-col items-center justify-center py-16 px-6 border border-[#E5E7EB] rounded-xl bg-[#F9FAFB] text-center gap-3"
        >
          <i class="pi pi-spin pi-spinner text-2xl text-[#6B7280]" aria-hidden="true"></i>
          <p class="text-[14px] text-[#4B5563]">جارٍ تحميل الإشارات المرجعية...</p>
        </section>

        <!-- Empty State -->
        <section
          v-else-if="!loading && !displayedBookmarks.length"
          class="flex flex-col items-center justify-center py-16 px-6 border border-dashed border-[#E5E7EB] rounded-xl bg-[#F9FAFB] text-center gap-3"
        >
          <div
            class="w-12 h-12 rounded-full bg-white flex items-center justify-center border border-[#E5E7EB] text-[#6B7280]"
          >
            <i class="pi pi-bookmark text-lg" aria-hidden="true"></i>
          </div>
          <div class="flex flex-col gap-1">
            <h2 class="text-[15px] font-semibold text-[#111827]">لا توجد إشارات مرجعية</h2>
            <p class="text-[13px] text-[#6B7280]">
              أضف موقعاً جديداً أو غيّر خيارات البحث والفلترة.
            </p>
          </div>
          <div class="flex items-center gap-2 mt-1">
            <Button
              v-if="hasActiveLocalFilters"
              label="إعادة ضبط التصفية"
              severity="secondary"
              outlined
              size="small"
              @click="resetAllFilters"
            />
            <Button
              label="إضافة أول إشارة"
              icon="pi pi-plus"
              size="small"
              class="p-button-primary-dark"
              @click="openCreate"
            />
          </div>
        </section>

        <!-- 3-Column Responsive Bookmark Card Grid -->
        <section
          v-else-if="viewMode === 'grid'"
          :aria-busy="loading"
          class="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-6 items-stretch"
          aria-label="شبكة الإشارات المرجعية"
        >
          <article
            v-for="(item, idx) in displayedBookmarks"
            :key="item.id ?? item.pk"
            class="group flex flex-col bg-white border border-[#E5E7EB] rounded-xl overflow-hidden hover:shadow-lg transition-shadow duration-150 ease-out h-full"
          >
            <!-- Top 16:9 Media / Preview Area -->
            <div
              class="relative aspect-video w-full overflow-hidden bg-[#F3F4F6] border-b border-[#E5E7EB]"
            >
              <!-- Optional Image Thumbnail if returned by backend -->
              <img
                v-if="item.thumbnail || item.image"
                :src="item.thumbnail || item.image"
                :alt="item.title || item.url"
                class="w-full h-full object-cover"
              />
              <!-- Stylized Colored Banner with Large Initial Letter -->
              <div
                v-else
                class="w-full h-full flex flex-col items-center justify-center gap-1 select-none px-4"
                :style="getBannerStyle(idx)"
              >
                <span class="text-4xl font-bold tracking-tight">
                  {{ getInitial(item.title || item.url) }}
                </span>
                <span class="font-mono text-[12px] opacity-80 truncate max-w-full" dir="ltr">
                  {{ extractDomain(item.url) }}
                </span>
              </div>

              <!-- Top-left Floating Circular Action Buttons on Hover -->
              <div
                class="absolute top-3 left-3 flex items-center gap-1.5 opacity-0 group-hover:opacity-100 focus-within:opacity-100 transition-opacity duration-150"
              >
                <a
                  :href="safeUrl(item.url)"
                  target="_blank"
                  rel="noopener noreferrer"
                  title="فتح الرابط"
                  aria-label="فتح الرابط"
                  class="w-8 h-8 rounded-full bg-white text-[#111827] border border-[#E5E7EB] shadow-sm flex items-center justify-center hover:bg-[#F3F4F6] transition-colors"
                >
                  <i class="pi pi-external-link text-xs" aria-hidden="true"></i>
                </a>

                <button
                  type="button"
                  @click="copyUrl(item.url)"
                  title="نسخ الرابط"
                  aria-label="نسخ الرابط"
                  class="w-8 h-8 rounded-full bg-white text-[#111827] border border-[#E5E7EB] shadow-sm flex items-center justify-center hover:bg-[#F3F4F6] transition-colors"
                >
                  <i class="pi pi-copy text-xs" aria-hidden="true"></i>
                </button>

                <button
                  type="button"
                  @click="runAction(() => store.toggleFavorite(item))"
                  :aria-pressed="Boolean(item.is_favorite)"
                  :title="item.is_favorite ? 'إزالة من المفضلة' : 'إضافة للمفضلة'"
                  :aria-label="item.is_favorite ? 'إزالة من المفضلة' : 'إضافة للمفضلة'"
                  class="w-8 h-8 rounded-full bg-white border border-[#E5E7EB] shadow-sm flex items-center justify-center hover:bg-[#F3F4F6] transition-colors"
                  :class="item.is_favorite ? 'text-[#D97706]' : 'text-[#111827]'"
                >
                  <i
                    :class="[item.is_favorite ? 'pi pi-star-fill' : 'pi pi-star', 'text-xs']"
                    aria-hidden="true"
                  ></i>
                </button>

                <button
                  type="button"
                  @click="openEdit(item)"
                  title="تعديل"
                  aria-label="تعديل الإشارة"
                  class="w-8 h-8 rounded-full bg-white text-[#111827] border border-[#E5E7EB] shadow-sm flex items-center justify-center hover:bg-[#F3F4F6] transition-colors"
                >
                  <i class="pi pi-pencil text-xs" aria-hidden="true"></i>
                </button>

                <button
                  type="button"
                  @click="confirmDelete(item)"
                  title="حذف"
                  aria-label="حذف الإشارة"
                  class="w-8 h-8 rounded-full bg-white text-[#DC2626] border border-[#E5E7EB] shadow-sm flex items-center justify-center hover:bg-[#FEE2E2] transition-colors"
                >
                  <i class="pi pi-trash text-xs" aria-hidden="true"></i>
                </button>
              </div>
            </div>

            <!-- Card Body -->
            <div class="p-4 flex flex-col gap-2 flex-1">
              <!-- Meta Row: Domain/URL on Right, Link-Kind Tag on Left -->
              <div class="flex items-center justify-between gap-2">
                <a
                  :href="safeUrl(item.url)"
                  target="_blank"
                  rel="noopener noreferrer"
                  class="font-mono text-[12px] text-[#6B7280] hover:text-[#111827] truncate"
                  dir="ltr"
                >
                  {{ extractDomain(item.url) }}
                </a>

                <span
                  :class="[
                    'shrink-0 text-[12px] font-medium px-2.5 py-0.5 rounded-full',
                    item.link_kind === 'module'
                      ? 'bg-[#D1FAE5] text-[#065F46]'
                      : 'bg-[#EFF6FF] text-[#1D4ED8]',
                  ]"
                >
                  {{ linkKindLabel(item.link_kind) }}
                </span>
              </div>

              <!-- Bold Arabic Title -->
              <h2 class="text-[15px] font-semibold text-[#111827] line-clamp-2 leading-snug">
                {{ item.title || item.url }}
              </h2>

              <!-- Subtle 2-line Notes Preview -->
              <p v-if="item.notes" class="text-[13px] text-[#6B7280] line-clamp-2 leading-relaxed">
                {{ item.notes }}
              </p>

              <!-- Footer Row: Category Chip + Favorite Badge -->
              <footer
                class="mt-auto pt-2 flex items-center justify-between gap-2 border-t border-[#F3F4F6]"
              >
                <span
                  class="inline-flex items-center gap-1.5 text-[12px] font-medium text-[#4B5563] bg-[#F3F4F6] px-2.5 py-1 rounded-full truncate"
                >
                  <i class="pi pi-tag text-[11px] text-[#6B7280]" aria-hidden="true"></i>
                  <span class="truncate">{{ item.category || linkKindLabel(item.link_kind) }}</span>
                </span>

                <span
                  v-if="item.is_favorite"
                  class="shrink-0 inline-flex items-center gap-1 text-[12px] font-medium px-2.5 py-1 rounded-full bg-[#FEF3C7] text-[#92400E]"
                >
                  <i class="pi pi-star-fill text-[10px]" aria-hidden="true"></i>
                  <span>مفضلة</span>
                </span>
              </footer>
            </div>
          </article>
        </section>

        <!-- List View Mode -->
        <section
          v-else
          :aria-busy="loading"
          class="flex flex-col gap-3"
          aria-label="قائمة الإشارات المرجعية"
        >
          <article
            v-for="(item, idx) in displayedBookmarks"
            :key="item.id ?? item.pk"
            class="flex flex-col sm:flex-row sm:items-center justify-between gap-4 p-4 bg-white border border-[#E5E7EB] rounded-xl hover:shadow-sm transition-shadow duration-150"
          >
            <div class="flex items-center gap-4 min-w-0">
              <div
                class="w-20 aspect-video rounded-lg overflow-hidden border border-[#E5E7EB] shrink-0 flex items-center justify-center"
                :style="getBannerStyle(idx)"
              >
                <img
                  v-if="item.thumbnail || item.image"
                  :src="item.thumbnail || item.image"
                  :alt="item.title || item.url"
                  class="w-full h-full object-cover"
                />
                <span v-else class="text-[16px] font-bold">
                  {{ getInitial(item.title || item.url) }}
                </span>
              </div>

              <div class="flex flex-col gap-1 min-w-0">
                <div class="flex items-center gap-2 flex-wrap">
                  <h2 class="text-[15px] font-semibold text-[#111827] truncate">
                    {{ item.title || item.url }}
                  </h2>
                  <span
                    :class="[
                      'shrink-0 text-[12px] font-medium px-2.5 py-0.5 rounded-full',
                      item.link_kind === 'module'
                        ? 'bg-[#D1FAE5] text-[#065F46]'
                        : 'bg-[#EFF6FF] text-[#1D4ED8]',
                    ]"
                  >
                    {{ linkKindLabel(item.link_kind) }}
                  </span>
                  <span
                    v-if="item.is_favorite"
                    class="shrink-0 text-[12px] font-medium px-2.5 py-0.5 rounded-full bg-[#FEF3C7] text-[#92400E]"
                  >
                    مفضلة
                  </span>
                </div>

                <p v-if="item.notes" class="text-[13px] text-[#6B7280] truncate">
                  {{ item.notes }}
                </p>

                <a
                  :href="safeUrl(item.url)"
                  target="_blank"
                  rel="noopener noreferrer"
                  class="font-mono text-[12px] text-[#6B7280] hover:text-[#111827] truncate"
                  dir="ltr"
                >
                  {{ item.url }}
                </a>
              </div>
            </div>

            <div class="flex items-center gap-1 shrink-0">
              <a
                :href="safeUrl(item.url)"
                target="_blank"
                rel="noopener noreferrer"
                aria-label="فتح الرابط"
                class="p-button p-component p-button-icon-only p-button-text p-button-rounded p-button-sm"
              >
                <span class="pi pi-external-link"></span>
              </a>
              <Button
                icon="pi pi-copy"
                text
                rounded
                size="small"
                aria-label="نسخ الرابط"
                @click="copyUrl(item.url)"
              />
              <Button
                :icon="item.is_favorite ? 'pi pi-star-fill' : 'pi pi-star'"
                text
                rounded
                size="small"
                :class="item.is_favorite ? '!text-[#D97706]' : ''"
                :aria-pressed="Boolean(item.is_favorite)"
                :aria-label="item.is_favorite ? 'إزالة من المفضلة' : 'إضافة للمفضلة'"
                @click="runAction(() => store.toggleFavorite(item))"
              />
              <Button
                icon="pi pi-pencil"
                text
                rounded
                size="small"
                aria-label="تعديل"
                @click="openEdit(item)"
              />
              <Button
                icon="pi pi-trash"
                text
                rounded
                size="small"
                severity="danger"
                aria-label="حذف"
                @click="confirmDelete(item)"
              />
            </div>
          </article>
        </section>

        <!-- Bottom Server Pagination Bar (matches store.pagination) -->
        <nav
          v-if="pagination.count > pagination.pageSize"
          class="mt-auto pt-4 border-t border-[#E5E7EB] flex items-center justify-between gap-4"
          aria-label="صفحات الإشارات المرجعية"
        >
          <span class="text-[13px] text-[#6B7280] tabular-nums">
            إجمالي النتائج: {{ pagination.count }}
          </span>

          <div class="flex items-center gap-2">
            <Button
              label="السابق"
              icon="pi pi-chevron-right"
              icon-pos="left"
              severity="secondary"
              outlined
              size="small"
              :disabled="!pagination.previous || loading"
              @click="changePage(pagination.page - 1)"
            />
            <span class="text-[13px] font-medium text-[#111827] tabular-nums px-3">
              صفحة {{ pagination.page }}
            </span>
            <Button
              label="التالي"
              icon="pi pi-chevron-left"
              icon-pos="right"
              severity="secondary"
              outlined
              size="small"
              :disabled="!pagination.next || loading"
              @click="changePage(pagination.page + 1)"
            />
          </div>
        </nav>
      </main>
    </div>

    <!-- PrimeVue v4 Modal Dialog for Add / Edit Bookmark -->
    <Dialog
      v-model:visible="formOpen"
      modal
      dir="rtl"
      :header="editingId !== null ? 'تعديل الإشارة المرجعية' : 'إضافة إشارة مرجعية'"
      :style="{ width: '32rem', maxWidth: '94vw' }"
      @hide="closeForm"
    >
      <form id="bookmark-editor-form" @submit.prevent="saveBookmark" class="flex flex-col gap-4">
        <!-- العنوان -->
        <div class="flex flex-col gap-1.5">
          <label for="bm-title" class="text-[13px] font-medium text-[#111827]">العنوان</label>
          <InputText
            id="bm-title"
            v-model.trim="form.title"
            maxlength="160"
            placeholder="مثال: توثيق Vue 3 الرسمي"
            class="w-full"
          />
        </div>

        <!-- نوع الرابط -->
        <div class="flex flex-col gap-1.5">
          <label for="bm-link-kind" class="text-[13px] font-medium text-[#111827]"
            >نوع الرابط</label
          >
          <Select
            id="bm-link-kind"
            v-model="form.link_kind"
            :options="linkKindOptions"
            option-label="label"
            option-value="value"
            class="w-full"
          />
        </div>

        <!-- الرابط -->
        <div class="flex flex-col gap-1.5">
          <label for="bm-url" class="text-[13px] font-medium text-[#111827]">الرابط</label>
          <InputText
            id="bm-url"
            v-model.trim="form.url"
            :type="form.link_kind === 'external' ? 'url' : 'text'"
            dir="ltr"
            required
            :placeholder="form.link_kind === 'external' ? 'https://example.com' : '/مسار-الوحدة'"
            class="w-full font-mono"
          />
        </div>

        <!-- ملاحظات -->
        <div class="flex flex-col gap-1.5">
          <label for="bm-notes" class="text-[13px] font-medium text-[#111827]">ملاحظات</label>
          <Textarea
            id="bm-notes"
            v-model.trim="form.notes"
            rows="3"
            placeholder="أضف وصفاً مختصراً أو ملاحظات مفيدة..."
            class="w-full"
          />
        </div>

        <!-- مفضلة -->
        <div class="flex items-center gap-2">
          <Checkbox v-model="form.is_favorite" input-id="bm-favorite" binary />
          <label for="bm-favorite" class="text-[13px] font-medium text-[#111827] cursor-pointer">
            مفضلة
          </label>
        </div>

        <p
          v-if="formError"
          role="alert"
          class="px-3 py-2 rounded-lg bg-[#FEE2E2] text-[#991B1B] text-[13px]"
        >
          {{ formError }}
        </p>
      </form>

      <template #footer>
        <div class="flex items-center justify-end gap-2">
          <Button
            label="إلغاء"
            text
            severity="secondary"
            :disabled="submitting"
            @click="closeForm"
          />
          <Button
            type="submit"
            form="bookmark-editor-form"
            :label="submitting ? 'جارٍ الحفظ...' : 'حفظ'"
            :loading="submitting"
            class="p-button-primary-dark"
          />
        </div>
      </template>
    </Dialog>
  </div>
</template>

<script setup>
import { computed, onBeforeUnmount, reactive, ref, watch } from 'vue'
import { storeToRefs } from 'pinia'
import Button from 'primevue/button'
import InputText from 'primevue/inputtext'
import IconField from 'primevue/iconfield'
import InputIcon from 'primevue/inputicon'
import Select from 'primevue/select'
import Dialog from 'primevue/dialog'
import Textarea from 'primevue/textarea'
import Checkbox from 'primevue/checkbox'
import { useWebsitesBookmarkStore } from '@/stores/websites_bookmark/websites_bookmark'

const store = useWebsitesBookmarkStore()
const { bookmarks, loading, submitting, error, filters, pagination, stats } = storeToRefs(store)

// UI Layout States
const sidebarCollapsed = ref(false)
const mobileSidebarOpen = ref(false)
const viewMode = ref('grid')
const copiedUrl = ref(false)

// Sidebar / Quick Filter States
const selectedLinkKind = ref('') // '' | 'external' | 'module'
const selectedCategory = ref(null)

// Dialog Form States (matches original websites_bookmark.vue contract)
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

// Select Options mapped to backend API values
const orderingOptions = [
  { label: 'الأحدث أولاً', value: '-created_at' },
  { label: 'الأقدم أولاً', value: 'created_at' },
  { label: 'العنوان: أ إلى ي', value: 'title' },
  { label: 'العنوان: ي إلى أ', value: '-title' },
]

const favoriteFilterOptions = [
  { label: 'كل الإشارات', value: '' },
  { label: 'المفضلة فقط', value: 'true' },
]

const linkKindOptions = [
  { label: 'رابط خارجي', value: 'external' },
  { label: 'وحدة داخلية', value: 'module' },
]

// Primary Navigation Filters
const primaryFilters = computed(() => [
  {
    id: 'all',
    label: 'كل الإشارات',
    icon: 'pi pi-bookmark',
    count: stats.value?.total ?? pagination.value?.count ?? null,
  },
  {
    id: 'favorites',
    label: 'المفضلة',
    icon: 'pi pi-star',
    count: stats.value?.favorites ?? null,
  },
  {
    id: 'external',
    label: 'روابط خارجية',
    icon: 'pi pi-external-link',
    count: null,
  },
  {
    id: 'module',
    label: 'وحدات داخلية',
    icon: 'pi pi-th-large',
    count: null,
  },
])

// Categories normalized from store.stats.categories (supports strings or objects)
const categoryList = computed(() => {
  const raw = stats.value?.categories || []
  return raw
    .map((cat) => {
      if (typeof cat === 'string') return { name: cat, count: null }
      if (cat && typeof cat === 'object') {
        return {
          name: cat.name || cat.title || cat.label || '',
          count: cat.count ?? null,
        }
      }
      return null
    })
    .filter((c) => c && c.name)
})

// Filtered list combining server-fetched bookmarks + local quick link_kind/category pills
const displayedBookmarks = computed(() => {
  return bookmarks.value.filter((item) => {
    if (selectedLinkKind.value && item.link_kind !== selectedLinkKind.value) {
      return false
    }
    if (selectedCategory.value && item.category !== selectedCategory.value) {
      return false
    }
    return true
  })
})

const currentSectionTitle = computed(() => {
  if (selectedCategory.value) return selectedCategory.value
  if (selectedLinkKind.value === 'external') return 'روابط خارجية'
  if (selectedLinkKind.value === 'module') return 'وحدات داخلية'
  if (filters.value.is_favorite === 'true') return 'المفضلة'
  return 'الإشارات المرجعية'
})

const hasActiveLocalFilters = computed(() =>
  Boolean(
    filters.value.search ||
    filters.value.is_favorite ||
    selectedLinkKind.value ||
    selectedCategory.value,
  ),
)

// Server-side debounced search/sort/favorite watch (exact same behavior as original component)
let debounceTimer
let copyTimer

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
  window.clearTimeout(copyTimer)
})

// Navigation & Filter Handlers
function toggleSidebar() {
  if (window.innerWidth < 1024) {
    mobileSidebarOpen.value = false
  } else {
    sidebarCollapsed.value = !sidebarCollapsed.value
  }
}

function isPrimaryFilterActive(id) {
  if (selectedCategory.value) return false
  if (id === 'all') return !filters.value.is_favorite && !selectedLinkKind.value
  if (id === 'favorites') return filters.value.is_favorite === 'true' && !selectedLinkKind.value
  if (id === 'external') return selectedLinkKind.value === 'external'
  if (id === 'module') return selectedLinkKind.value === 'module'
  return false
}

function selectPrimaryFilter(id) {
  selectedCategory.value = null
  mobileSidebarOpen.value = false

  if (id === 'all') {
    filters.value.is_favorite = ''
    selectedLinkKind.value = ''
  } else if (id === 'favorites') {
    filters.value.is_favorite = 'true'
    selectedLinkKind.value = ''
  } else if (id === 'external') {
    filters.value.is_favorite = ''
    selectedLinkKind.value = 'external'
  } else if (id === 'module') {
    filters.value.is_favorite = ''
    selectedLinkKind.value = 'module'
  }
}

function selectCategory(catName) {
  selectedCategory.value = selectedCategory.value === catName ? null : catName
  mobileSidebarOpen.value = false
}

function resetAllFilters() {
  filters.value.search = ''
  filters.value.is_favorite = ''
  selectedLinkKind.value = ''
  selectedCategory.value = null
}

// Helpers
const bannerPalettes = [
  { backgroundColor: '#EFF6FF', color: '#1D4ED8' },
  { backgroundColor: '#ECFDF5', color: '#047857' },
  { backgroundColor: '#F3E8FF', color: '#6D28D9' },
  { backgroundColor: '#FEF3C7', color: '#92400E' },
  { backgroundColor: '#E0F2FE', color: '#075985' },
  { backgroundColor: '#FCE7F3', color: '#BE185D' },
]

function getBannerStyle(index) {
  return bannerPalettes[index % bannerPalettes.length]
}

function getCategoryBadgeStyle(index) {
  return bannerPalettes[index % bannerPalettes.length]
}

function getInitial(value = '') {
  return String(value).trim().charAt(0).toUpperCase() || '؟'
}

function extractDomain(url = '') {
  if (!url) return ''
  try {
    if (url.startsWith('http://') || url.startsWith('https://')) {
      return new URL(url).hostname.replace(/^www\./, '')
    }
    return url
  } catch {
    return url
  }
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
    copiedUrl.value = true
    window.clearTimeout(copyTimer)
    copyTimer = window.setTimeout(() => {
      copiedUrl.value = false
    }, 1800)
  } catch {
    store.error = 'تعذّر نسخ الرابط. تحقق من أذونات الحافظة في المتصفح.'
  }
}

// CRUD & Form Actions (exact same contract as original websites_bookmark.vue)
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

<style scoped>
/* PrimeVue v4 Minimalist Pill & Dark Primary Overrides */
:deep(.search-pill .p-inputtext) {
  border-radius: 9999px;
  background-color: #f3f4f6;
  border-color: transparent;
  padding-right: 2.5rem;
  padding-left: 1rem;
  height: 38px;
  font-size: 13px;
}

:deep(.search-pill .p-inputtext:focus) {
  background-color: #ffffff;
  border-color: #d1d5db;
  box-shadow: none;
}

:deep(.p-button.p-button-primary-dark) {
  background-color: #111827;
  border-color: #111827;
  color: #ffffff;
}

:deep(.p-button.p-button-primary-dark:hover) {
  background-color: #1f2937;
  border-color: #1f2937;
}

.no-scrollbar::-webkit-scrollbar {
  display: none;
}
.no-scrollbar {
  -ms-overflow-style: none;
  scrollbar-width: none;
}
</style>

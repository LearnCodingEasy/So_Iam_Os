<!-- src/components/websites_bookmark/BookmarkFormDialog.vue -->
<template>
  <Dialog
    :visible="visible"
    modal
    dir="rtl"
    :header="isEdit ? 'تعديل الإشارة المرجعية' : 'إضافة إشارة مرجعية'"
    :style="{ width: '36rem', maxWidth: '94vw' }"
    @update:visible="$emit('update:visible', $event)"
  >
    <form id="bm-form" class="grid grid-cols-1 sm:grid-cols-2 gap-4" @submit.prevent="submit">
      <div class="flex flex-col gap-1.5 sm:col-span-2">
        <label class="text-[13px] font-medium text-[#111827]">العنوان</label>
        <InputText v-model.trim="local.title" maxlength="160" required />
      </div>

      <div class="flex flex-col gap-1.5">
        <label class="text-[13px] font-medium text-[#111827]">نوع الرابط</label>
        <Select
          v-model="local.link_kind"
          :options="kindOptions"
          option-label="label"
          option-value="value"
        />
      </div>

      <div class="flex flex-col gap-1.5">
        <label class="text-[13px] font-medium text-[#111827]">الرابط</label>
        <InputText v-model.trim="local.url" dir="ltr" class="font-mono" required />
      </div>

      <!-- القسم: كتابة قسم جديد أو اختيار قسم حالي -->
      <div class="flex flex-col gap-1.5">
        <label for="bm-category" class="text-[13px] font-medium text-[#111827]">
          القسم (يُنشأ تلقائياً إذا لم يكن موجوداً)
        </label>
        <AutoComplete
          id="bm-category"
          v-model="local.category"
          :suggestions="filteredCategories"
          dropdown
          force-selection="false"
          placeholder="مثال: Design أو أدوات AI"
          class="w-full"
          @complete="searchCategories"
        />
      </div>

      <div class="flex flex-col gap-1.5">
        <label class="text-[13px] font-medium text-[#111827]">المجلد</label>
        <InputText v-model.trim="local.folder" maxlength="100" />
      </div>

      <div class="flex flex-col gap-1.5 sm:col-span-2">
        <label class="text-[13px] font-medium text-[#111827]">الوسوم (مفصولة بفاصلة)</label>
        <InputText v-model="tagsText" placeholder="vue, django, docs" dir="ltr" />
      </div>

      <div class="flex flex-col gap-1.5 sm:col-span-2">
        <label class="text-[13px] font-medium text-[#111827]">ملاحظات</label>
        <Textarea v-model.trim="local.notes" rows="3" />
      </div>

      <div class="flex flex-wrap items-center gap-5 sm:col-span-2">
        <label class="flex items-center gap-2 text-[13px] cursor-pointer">
          <Checkbox v-model="local.is_favorite" binary />
          <span>مفضلة</span>
        </label>
        <label class="flex items-center gap-2 text-[13px] cursor-pointer">
          <Checkbox v-model="local.is_shared" binary />
          <span>مشاركة</span>
        </label>
        <label class="flex items-center gap-2 text-[13px] cursor-pointer">
          <Checkbox v-model="local.is_archived" binary />
          <span>أرشيف</span>
        </label>
      </div>
    </form>

    <template #footer>
      <Button
        label="إلغاء"
        text
        severity="secondary"
        :disabled="submitting"
        @click="$emit('update:visible', false)"
      />
      <Button
        type="submit"
        form="bm-form"
        label="حفظ"
        :loading="submitting"
        class="p-button-primary-dark"
      />
    </template>
  </Dialog>
</template>

<script setup>
import { reactive, ref, watch } from 'vue'
import AutoComplete from 'primevue/autocomplete'
import Button from 'primevue/button'
import Checkbox from 'primevue/checkbox'
import Dialog from 'primevue/dialog'
import InputText from 'primevue/inputtext'
import Select from 'primevue/select'
import Textarea from 'primevue/textarea'

const props = defineProps({
  visible: Boolean,
  initialData: { type: Object, default: null },
  categories: { type: Array, default: () => [] },
  isEdit: Boolean,
  submitting: Boolean,
})

const emit = defineEmits(['update:visible', 'save'])

const kindOptions = [
  { label: 'رابط خارجي', value: 'external' },
  { label: 'وحدة داخلية', value: 'module' },
]

const local = reactive({
  title: '',
  url: '',
  link_kind: 'external',
  category: '',
  folder: '',
  notes: '',
  is_favorite: false,
  is_shared: false,
  is_archived: false,
})
const tagsText = ref('')
const filteredCategories = ref([])

function normalizeCategoryValue(val) {
  if (!val) return ''
  if (typeof val === 'string') return val.trim()
  return String(val.name || val.label || '').trim()
}

function searchCategories(event) {
  const query = (event.query || '').trim().toLowerCase()
  const names = props.categories.map((c) => (typeof c === 'string' ? c : c?.name)).filter(Boolean)

  filteredCategories.value = query ? names.filter((n) => n.toLowerCase().includes(query)) : names
}

watch(
  () => [props.visible, props.initialData],
  ([open, data]) => {
    if (!open) return
    Object.assign(local, {
      title: data?.title || '',
      url: data?.url || '',
      link_kind: data?.link_kind || 'external',
      category: data?.category || '',
      folder: data?.folder || '',
      notes: data?.notes || '',
      is_favorite: Boolean(data?.is_favorite),
      is_shared: Boolean(data?.is_shared),
      is_archived: Boolean(data?.is_archived),
    })
    tagsText.value = Array.isArray(data?.tags) ? data.tags.join(', ') : ''
    filteredCategories.value = props.categories
      .map((c) => (typeof c === 'string' ? c : c?.name))
      .filter(Boolean)
  },
  { immediate: true },
)

function submit() {
  const category = normalizeCategoryValue(local.category)
  const tags = tagsText.value
    .split(',')
    .map((t) => t.trim().toLowerCase())
    .filter(Boolean)

  emit('save', {
    ...local,
    title: local.title.trim() || local.url.trim(),
    category,
    tags,
  })
}
</script>

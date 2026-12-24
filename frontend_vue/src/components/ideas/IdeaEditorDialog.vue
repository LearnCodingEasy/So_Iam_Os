<template>
  <prime_dialog
    :visible="visible"
    modal
    :header="editingId ? 'تعديل الفكرة' : 'إضافة فكرة'"
    :style="{ width: 'min(680px, 94vw)' }"
    :draggable="false"
    @update:visible="$emit('update:visible', $event)"
  >
    <form class="grid gap-4 pt-1" @submit.prevent="$emit('submit')">
      <div class="flex flex-col gap-1.5">
        <label class="text-xs font-semibold">عنوان الفكرة</label>
        <prime_input_text v-model.trim="form.title" required maxlength="255" class="w-full" />
      </div>

      <div class="flex flex-col gap-1.5">
        <label class="text-xs font-semibold">الوصف</label>
        <prime_textarea v-model="form.description" rows="4" auto-resize class="w-full" />
      </div>

      <div class="grid grid-cols-1 sm:grid-cols-2 gap-3">
        <div class="flex flex-col gap-1.5">
          <label class="text-xs font-semibold">التصنيف</label>
          <prime_input_text
            v-model.trim="form.category"
            placeholder="مثال: تعليم، منتج، أعمال"
            class="w-full"
          />
        </div>
        <div class="flex flex-col gap-1.5">
          <label class="text-xs font-semibold">الأولوية</label>
          <prime_select
            v-model="form.priority"
            :options="priorityOptions"
            optionLabel="label"
            optionValue="value"
            class="w-full"
          />
        </div>
      </div>

      <div class="flex flex-col gap-1.5">
        <label class="text-xs font-semibold">الوسوم (افصل بينها بفاصلة)</label>
        <prime_input_text
          :modelValue="tagsInput"
          placeholder="تعلم، AI، مشروع"
          class="w-full"
          @update:modelValue="$emit('update:tagsInput', $event)"
        />
      </div>

      <div class="grid grid-cols-1 sm:grid-cols-2 gap-3">
        <div class="flex flex-col gap-1.5">
          <label class="text-xs font-semibold">المصدر</label>
          <prime_input_text v-model.trim="form.source" placeholder="المصدر" class="w-full" />
        </div>
        <div class="flex flex-col gap-1.5">
          <label class="text-xs font-semibold">رابط الفكرة</label>
          <prime_input_text
            v-model.trim="form.source_url"
            placeholder="https://..."
            class="w-full"
          />
        </div>
      </div>

      <div class="flex flex-col gap-1.5">
        <label class="text-xs font-semibold">ملاحظات</label>
        <prime_textarea v-model="form.notes" rows="3" auto-resize class="w-full" />
      </div>

      <div class="flex justify-end gap-2 pt-2">
        <prime_button
          label="إلغاء"
          severity="secondary"
          text
          type="button"
          @click="$emit('update:visible', false)"
        />
        <prime_button label="حفظ الفكرة" icon="pi pi-check" type="submit" :loading="saving" />
      </div>
    </form>
  </prime_dialog>
</template>

<script setup>
defineProps({
  visible: { type: Boolean, default: false },
  editingId: { type: [Number, String, null], default: null },
  form: { type: Object, required: true },
  tagsInput: { type: String, default: '' },
  priorityOptions: { type: Array, default: () => [] },
  saving: { type: Boolean, default: false },
})

defineEmits(['update:visible', 'update:tagsInput', 'submit'])
</script>

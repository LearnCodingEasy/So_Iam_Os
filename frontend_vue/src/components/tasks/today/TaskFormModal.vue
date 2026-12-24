<template>
  <prime_dialog
    :visible="visible"
    :header="editingId ? 'تعديل المهمة' : 'مهمة جديدة'"
    modal
    class="w-full max-w-lg"
    @update:visible="$emit('update:visible', $event)"
  >
    <form class="space-y-4 pt-1" @submit.prevent="$emit('submit')">
      <div class="flex flex-col gap-1.5">
        <label class="text-xs font-semibold">العنوان</label>
        <prime_input_text v-model.trim="form.title" required class="w-full" />
      </div>

      <div class="flex flex-col gap-1.5">
        <label class="text-xs font-semibold">الوصف</label>
        <prime_textarea v-model="form.description" rows="3" class="w-full" />
      </div>

      <div class="grid grid-cols-1 sm:grid-cols-2 gap-3">
        <div class="flex flex-col gap-1.5">
          <label class="text-xs font-semibold">التاريخ</label>
          <prime_input_text v-model="form.scheduled_date" type="date" required class="w-full" />
        </div>
        <div class="flex flex-col gap-1.5">
          <label class="text-xs font-semibold">وقت البداية</label>
          <prime_input_text v-model="form.scheduled_start" type="time" class="w-full" />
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
        <div class="flex flex-col gap-1.5">
          <label class="text-xs font-semibold">الحالة</label>
          <prime_select
            v-model="form.status"
            :options="statusOptions"
            optionLabel="label"
            optionValue="value"
            class="w-full"
          />
        </div>
        <div class="flex flex-col gap-1.5 sm:col-span-2">
          <label class="text-xs font-semibold">المدة المتوقعة (دقيقة)</label>
          <prime_input_text
            v-model.number="form.estimated_minutes"
            type="number"
            min="0"
            class="w-full"
          />
        </div>
      </div>

      <div class="flex justify-end gap-2 pt-2">
        <prime_button
          label="إلغاء"
          severity="secondary"
          text
          @click="$emit('update:visible', false)"
        />
        <prime_button type="submit" label="حفظ" icon="pi pi-check" :loading="saving" />
      </div>
    </form>
  </prime_dialog>
</template>

<script setup>
const priorityOptions = [
  { label: 'Low', value: 'low' },
  { label: 'Medium', value: 'medium' },
  { label: 'High', value: 'high' },
  { label: 'Critical', value: 'critical' },
]

const statusOptions = [
  { label: 'Pending', value: 'pending' },
  { label: 'In Progress', value: 'in_progress' },
  { label: 'Postponed', value: 'postponed' },
  { label: 'Cancelled', value: 'cancelled' },
]

defineProps({
  visible: { type: Boolean, default: false },
  editingId: { type: [Number, String, null], default: null },
  form: { type: Object, required: true },
  saving: { type: Boolean, default: false },
})

defineEmits(['update:visible', 'submit'])
</script>

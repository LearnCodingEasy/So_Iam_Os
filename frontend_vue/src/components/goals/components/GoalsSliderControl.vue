<template>
  <section class="goals-slider-bar" aria-label="التحكم في كثافة العرض">
    <div class="slider-header">
      <div class="slider-label">
        <i class="pi pi-sliders-h" />
        <span>كثافة العرض (عدد الأهداف لكل صفحة):</span>
        <strong>{{ modelValue }}</strong>
      </div>
      <HelpPopover
        title="زالق كثافة العرض"
        description="يتحكم في عدد بطاقات الأهداف المعروضة في الصفحة الواحدة لتسريع التصفح وتقليل ضغط الذاكرة."
        tip="يتم حفظ القيمة تلقائياً على جهازك."
      />
    </div>
    <prime_slider
      :modelValue="modelValue"
      :min="min"
      :max="max"
      :step="step"
      class="w-full"
      @update:modelValue="onChange"
    />
  </section>
</template>

<script setup>
import HelpPopover from '@/components/Shared/HelpPopover.vue'

const props = defineProps({
  modelValue: { type: Number, default: 20 },
  min: { type: Number, default: 6 },
  max: { type: Number, default: 40 },
  step: { type: Number, default: 2 },
})

const emit = defineEmits(['update:modelValue', 'change'])

function onChange(val) {
  emit('update:modelValue', val)
  emit('change', val)
}
</script>

<template>
  <prime_dialog
    :visible="visible"
    modal
    header="اقتراح الذكاء الاصطناعي"
    :style="{ width: 'min(760px, 94vw)' }"
    @update:visible="$emit('update:visible', $event)"
  >
    <div v-if="proposal" class="space-y-3 text-sm">
      <p class="m-0 font-medium">{{ proposal.summary || 'تم إعداد تحليل للفكرة.' }}</p>

      <div class="space-y-1">
        <h3 class="text-xs font-bold text-surface-600 m-0">التقييم المقترح</h3>
        <pre class="m-0 p-3 rounded-xl bg-surface-100 dark:bg-surface-900 overflow-auto text-xs">{{
          JSON.stringify(proposal.evaluation || {}, null, 2)
        }}</pre>
      </div>

      <div class="space-y-1">
        <h3 class="text-xs font-bold text-surface-600 m-0">الفرص والمخاطر</h3>
        <pre class="m-0 p-3 rounded-xl bg-surface-100 dark:bg-surface-900 overflow-auto text-xs">{{
          JSON.stringify({ opportunities: proposal.opportunities, risks: proposal.risks }, null, 2)
        }}</pre>
      </div>

      <div class="space-y-1">
        <h3 class="text-xs font-bold text-surface-600 m-0">المعرفة والمهارات المطلوبة</h3>
        <pre class="m-0 p-3 rounded-xl bg-surface-100 dark:bg-surface-900 overflow-auto text-xs">{{
          JSON.stringify(
            {
              required_knowledge: proposal.required_knowledge,
              missing_skills: proposal.missing_skills,
            },
            null,
            2,
          )
        }}</pre>
      </div>

      <div class="space-y-1">
        <h3 class="text-xs font-bold text-surface-600 m-0">اقتراح الهدف وخطة المشروع والمهام</h3>
        <pre class="m-0 p-3 rounded-xl bg-surface-100 dark:bg-surface-900 overflow-auto text-xs">{{
          JSON.stringify(
            {
              goal_suggestion: proposal.goal_suggestion,
              project_plan: proposal.project_plan,
              tasks: proposal.tasks,
            },
            null,
            2,
          )
        }}</pre>
      </div>

      <p class="text-xs text-surface-500 m-0">
        هذا اقتراح فقط؛ لن تتغير بيانات الفكرة أو تُنشأ سجلات تابعة إلا بعد موافقتك.
      </p>

      <div class="flex justify-end gap-2 pt-2">
        <prime_button
          label="إغلاق"
          severity="secondary"
          text
          @click="$emit('update:visible', false)"
        />
        <prime_button
          label="اعتماد الحقول المقترحة"
          icon="pi pi-check"
          :loading="approving"
          @click="$emit('approve')"
        />
      </div>
    </div>
  </prime_dialog>
</template>

<script setup>
defineProps({
  visible: { type: Boolean, default: false },
  proposal: { type: [Object, null], default: null },
  approving: { type: Boolean, default: false },
})

defineEmits(['update:visible', 'approve'])
</script>

<template>
  <prime_dialog
    :visible="visible"
    modal
    header="مقترح خطة الهدف — بانتظار موافقتك"
    :style="{ width: 'min(760px, 95vw)' }"
    :draggable="false"
    @update:visible="$emit('update:visible', $event)"
  >
    <div v-if="proposal" class="proposal-content" dir="auto">
      <p>{{ proposal.payload?.summary }}</p>
      <h4>معايير النجاح</h4>
      <ul>
        <li v-for="item in proposal.payload?.success_criteria || []" :key="item">{{ item }}</li>
      </ul>
      <h4>المراحل المقترحة</h4>
      <article
        v-for="(item, index) in proposal.payload?.milestones || []"
        :key="index"
        class="proposal-milestone"
      >
        <strong>{{ index + 1 }}. {{ item.title }}</strong>
        <p>{{ item.description }}</p>
        <small>{{ item.tasks?.length || 0 }} مهام مقترحة · وزن {{ item.weight || 0 }}%</small>
      </article>
      <div class="dialog-actions">
        <prime_button
          label="رفض المقترح"
          severity="danger"
          text
          :loading="approving"
          @click="$emit('reject')"
        />
        <prime_button
          label="اعتماد الخطة وإنشاء المراحل والمهام"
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
  visible: Boolean,
  proposal: Object,
  approving: Boolean,
})
defineEmits(['update:visible', 'reject', 'approve'])
</script>

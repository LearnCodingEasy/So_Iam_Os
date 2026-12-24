<template>
  <span class="help-trigger-wrap" @click.stop>
    <prime_button
      type="button"
      icon="pi pi-question-circle"
      rounded
      text
      severity="secondary"
      size="small"
      class="help-btn"
      :aria-label="`شرح ${title}`"
      @click="toggle"
    />
    <prime_popover ref="popoverRef" :dismissable="true" class="help-popover">
      <div class="help-content" dir="auto">
        <strong class="help-title">{{ title }}</strong>
        <p class="help-body">{{ description }}</p>
        <small v-if="tip" class="help-tip">
          <i class="pi pi-lightbulb" />
          {{ tip }}
        </small>
      </div>
    </prime_popover>
  </span>
</template>

<script setup>
import { ref } from 'vue'

defineProps({
  title: { type: String, required: true },
  description: { type: String, required: true },
  tip: { type: String, default: '' },
})

const popoverRef = ref(null)

function toggle(event) {
  popoverRef.value?.toggle(event)
}
</script>

<style scoped>
.help-trigger-wrap {
  display: inline-flex;
  align-items: center;
  vertical-align: middle;
}
.help-content {
  max-width: 280px;
  display: grid;
  gap: 0.35rem;
}
.help-title {
  font-size: 0.9rem;
}
.help-body {
  margin: 0;
  font-size: 0.84rem;
  line-height: 1.5;
  opacity: 0.9;
}
.help-tip {
  display: inline-flex;
  align-items: center;
  gap: 0.35rem;
  font-size: 0.78rem;
  opacity: 0.75;
}
</style>

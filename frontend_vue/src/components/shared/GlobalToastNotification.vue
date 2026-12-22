<template>
  <Toast
    position="bottom-right"
    :pt="{
      root: { class: 'global-toast-root' },
    }"
  />
</template>

<script setup>
import { onMounted, onUnmounted } from 'vue'
import { useToast } from 'primevue/usetoast'

import { registerToastInstance, unregisterToastInstance } from '@/services/Shared/toastService'
const toast = useToast()

onMounted(() => {
  registerToastInstance(toast)
})

onUnmounted(() => {
  unregisterToastInstance()
})
</script>

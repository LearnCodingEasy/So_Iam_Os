<script setup>
import { computed, onMounted } from 'vue'
import { useMessagesStore } from '@/stores/social/messagesStore'

// Switches between the Social experiences: saved people, member discovery and private messages.
const messages = useMessagesStore()
const unread = computed(() => messages.unread.unread_messages)
onMounted(() => messages.refreshUnread())
</script>

<template>
  <nav class="social-tabs" aria-label="Social sections">
    <router-link :to="{ name: 'social' }" class="social-tabs__link" exact-active-class="is-active">
      <i class="pi pi-address-book" aria-hidden="true" /> My people
    </router-link>
    <router-link
      :to="{ name: 'social-discover' }"
      class="social-tabs__link"
      exact-active-class="is-active"
    >
      <i class="pi pi-users" aria-hidden="true" /> Discover members
    </router-link>
    <router-link
      :to="{ name: 'social-messages' }"
      class="social-tabs__link"
      exact-active-class="is-active"
    >
      <i class="pi pi-comments" aria-hidden="true" /> Messages
      <span v-if="unread" class="social-tabs__badge" :aria-label="`${unread} unread messages`">{{
        unread > 99 ? '99+' : unread
      }}</span>
    </router-link>
  </nav>
</template>

<style scoped>
.social-tabs {
  display: flex;
  gap: 0.5rem;
  margin: 1rem 0;
  flex-wrap: wrap;
}
.social-tabs__link {
  display: inline-flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.55rem 1rem;
  border-radius: 999px;
  text-decoration: none;
  font-weight: 600;
  font-size: 0.9rem;
  color: var(--p-text-muted-color, #64748b);
  border: 1px solid var(--p-content-border-color, #e2e8f0);
}
.social-tabs__link:hover {
  color: var(--p-text-color, #0f172a);
}
.social-tabs__link:focus-visible {
  outline: 2px solid var(--ds-accent-1, #6366f1);
  outline-offset: 2px;
}
.social-tabs__link.is-active {
  background: var(--ds-accent-1, #6366f1);
  border-color: transparent;
  color: #fff;
}
.social-tabs__badge {
  background: var(--ds-danger, #ef4444);
  color: #fff;
  border-radius: 999px;
  font-size: 0.7rem;
  padding: 0.05rem 0.45rem;
}
</style>

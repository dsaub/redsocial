<script lang="ts" setup>
import errorIcon from '@/img/error.svg'
defineProps<{ message: string }>()
</script>

<template>
  <div class="error-box">
    <img :src="errorIcon" alt="Error" class="error-icon" />
    <p class="error-msg">{{ message }}</p>
  </div>
</template>

<style scoped>
.error-box {
  display: flex;
  align-items: center;
  gap: .75rem;
  padding: 1rem 1.25rem;
  background: var(--c-error-bg);
  border: 1px solid var(--c-error);
  border-radius: var(--r-sm);
  margin: .75rem 0;
}

.error-icon {
  width: 28px;
  height: 28px;
  flex-shrink: 0;
}

.error-msg {
  margin: 0;
  color: var(--c-error);
  font-weight: 500;
  font-size: .9rem;
}
</style>

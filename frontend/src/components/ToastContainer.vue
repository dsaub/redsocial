<template>
  <div class="toast-wrapper">
    <TransitionGroup name="toast">
      <div v-for="t in store.toasts" :key="t.id" class="toast-item" :class="`toast-${t.type}`">
        <span class="toast-dot" />
        <span class="toast-msg">{{ t.message }}</span>
        <button class="toast-close" @click="store.remove(t.id)">&times;</button>
        <div class="toast-bar" :style="{ animationDuration: t.timeout + 'ms' }" />
      </div>
    </TransitionGroup>
  </div>
</template>

<script setup lang="ts">
import { useToastStore } from '@/stores/toast'
const store = useToastStore()
</script>

<style scoped>
.toast-wrapper {
  position: fixed;
  top: 1rem;
  right: 1rem;
  z-index: 9999;
  display: flex;
  flex-direction: column;
  gap: .5rem;
  pointer-events: none;
}

.toast-item {
  position: relative;
  display: flex;
  align-items: center;
  gap: .625rem;
  padding: .75rem 1rem;
  border-radius: var(--r-sm);
  color: #fff;
  font-size: .875rem;
  font-weight: 500;
  min-width: 300px;
  max-width: 400px;
  pointer-events: auto;
  overflow: hidden;
  box-shadow: var(--s-md);
}

.toast-success { background: #059669; }
.toast-danger  { background: #dc2626; }
.toast-info    { background: #2563eb; }
.toast-primary { background: var(--c-primary); }

.toast-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: rgba(255,255,255,.5);
  flex-shrink: 0;
}

.toast-msg { flex: 1; }

.toast-close {
  background: none;
  border: none;
  color: rgba(255,255,255,.7);
  font-size: 1.2rem;
  cursor: pointer;
  padding: 0 .25rem;
  line-height: 1;
}

.toast-close:hover { color: #fff; }

.toast-bar {
  position: absolute;
  bottom: 0;
  left: 0;
  height: 3px;
  background: rgba(255,255,255,.35);
  animation: toast-shrink linear forwards;
}

@keyframes toast-shrink { from { width: 100%; } to { width: 0; } }

.toast-enter-active { animation: toast-in .25s ease; }
.toast-leave-active { animation: toast-out .2s ease forwards; }
.toast-move { transition: transform .2s ease; }

@keyframes toast-in  { from { transform: translateX(120%); opacity: 0; } to { transform: translateX(0); opacity: 1; } }
@keyframes toast-out { from { transform: translateX(0); opacity: 1; } to { transform: translateX(120%); opacity: 0; } }
</style>

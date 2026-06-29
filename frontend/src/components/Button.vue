<script setup lang="ts">
import { computed } from 'vue'
const props = defineProps<{ type?: string; to: string; class?: string }>()
const cls = computed(() => `btn btn-${props.type || 'primary'} ${props.class || ''}`)
</script>

<template>
  <RouterLink :to="to" :class="cls"><slot /></RouterLink>
</template>

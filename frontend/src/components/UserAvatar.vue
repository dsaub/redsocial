<script setup lang="ts">
import { computed, ref, watch } from "vue";
const props = withDefaults(
  defineProps<{ src?: string | null; name?: string; size?: number }>(),
  { name: "", size: 42 },
);
const failed = ref(false);
watch(
  () => props.src,
  () => {
    failed.value = false;
  },
);
const initials = computed(
  () =>
    props.name
      .trim()
      .split(/\s+/)
      .slice(0, 2)
      .map((word) => word[0])
      .join("")
      .toUpperCase() || "?",
);
</script>
<template>
  <span
    class="user-avatar"
    :style="{
      width: `${size}px`,
      height: `${size}px`,
      fontSize: `${size * 0.34}px`,
    }"
  >
    <img
      v-if="src && !failed"
      :src="src"
      :alt="`Avatar de ${name}`"
      @error="failed = true"
    />
    <span v-else role="img" :aria-label="`Avatar de ${name || 'usuario'}`">{{
      initials
    }}</span>
  </span>
</template>

<script setup>
defineProps({
    showText: {
        type: Boolean,
        default: true
    }
});
</script>

<template>
    <div class="loading">
        <span class="loader"></span>
        <span v-if="showText" class="loading-text">Cargando...</span>
    </div>
    
</template>

<style lang="css" scoped>
.loading {
    padding-top: 1rem;
    padding-bottom: 1rem;
}
.loader {
  display: inline-block;
  position: relative;
  width: 64px;
  height: 60px;
  margin-right: 8px;
  vertical-align: middle;
}
.loading-text {
  vertical-align: middle;
}
.loader::after {
  content: '';
  position: absolute;
  left: 0;
  bottom: 0;
  background: #e5e7eb;
  width: 64px;
  height: 32px;
  border-radius: 0 0 50px 50px;
  animation: move 0.5s linear infinite alternate;
}
.loader::before {
  content: '';
  position: absolute;
  left: 50%;
  top: 0;
  background: #FF3D00;
  width: 24px;
  height: 24px;
  transform: translateX(-50%) rotate(0deg);
  animation: rotate 2s linear infinite;
}

@keyframes rotate {
  100% { transform: translateX(-50%) rotate(360deg)}
}
@keyframes move {
  0% { transform: rotate(10deg)}
  100% { transform: rotate(-10deg)}
}
      
</style>

<script setup lang="ts">
import { RouterView } from "vue-router";
import { onMounted } from "vue";
import Header from "./components/Header.vue";
import { refreshToken } from "./globals";
import ToastContainer from "./components/ToastContainer.vue";

onMounted(() => refreshToken());
</script>

<template>
  <Header />
  <main id="main" class="main-content">
    <RouterView />
  </main>
  <ToastContainer />
</template>

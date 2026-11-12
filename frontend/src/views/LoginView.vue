<script setup lang="ts">
import { ref } from "vue";
import { useRouter } from "vue-router";
import { useAuth } from "@/stores/auth";
import { login, refreshToken } from "@/globals";
import { useToastStore } from "@/stores/toast";

const router = useRouter();
const { isAuthenticated } = useAuth();
const toast = useToastStore();
const username = ref("");
const password = ref("");
const isLoading = ref(false);

if (isAuthenticated.value) router.push("/");

async function executeLogin() {
  if (isLoading.value) return;
  isLoading.value = true;
  try {
    const ok = await login(username.value, password.value);
    if (ok) {
      await refreshToken();
      if (isAuthenticated.value) router.push("/");
    } else {
      toast.error("Usuario o contraseña incorrectos");
    }
  } finally {
    isLoading.value = false;
  }
}
</script>

<template>
  <div class="auth-layout">
    <aside class="auth-intro">
      <p class="eyebrow">VUELVE A LA CONVERSACIÓN</p>
      <h2>Tu comunidad.<br />Tu lugar.</h2>
      <p>Las ideas conectan cuando tenemos un espacio para compartirlas.</p>
      <div class="ornament" aria-hidden="true">✳</div>
    </aside>
    <div class="page-card auth-card">
      <h1 class="page-title">Iniciar sesión</h1>
      <p class="page-subtitle">
        Qué bien verte de nuevo. Entra y ponte al día.
      </p>
      <form @submit.prevent="executeLogin">
        <label class="form-label fw-semibold" for="username">Usuario</label>
        <input
          id="username"
          v-model="username"
          type="text"
          class="form-control"
          placeholder="Tu usuario"
          autocomplete="username"
          required
        />

        <label class="form-label fw-semibold mt-3" for="password"
          >Contraseña</label
        >
        <input
          id="password"
          v-model="password"
          type="password"
          class="form-control"
          placeholder="Tu contraseña"
          autocomplete="current-password"
          required
        />

        <button
          class="btn btn-primary w-100 mt-4"
          type="submit"
          :disabled="isLoading"
        >
          {{ isLoading ? "Entrando..." : "Iniciar sesión" }}
        </button>
      </form>
      <p class="auth-switch">
        ¿No tienes cuenta? <RouterLink to="/register">Regístrate</RouterLink>
      </p>
    </div>
  </div>
</template>

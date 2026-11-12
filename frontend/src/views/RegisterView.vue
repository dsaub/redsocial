<script setup lang="ts">
import { ref } from "vue";
import { useRouter } from "vue-router";
import axios from "axios";
import { login, refreshToken } from "@/globals";
import { useToastStore } from "@/stores/toast";

const router = useRouter();
const toast = useToastStore();
const username = ref("");
const fullName = ref("");
const email = ref("");
const password = ref("");
const repeat = ref("");
const loading = ref(false);

async function register() {
  if (loading.value) return;
  if (!/^[a-zA-Z0-9_]{3,30}$/.test(username.value)) {
    return toast.error(
      "El usuario debe tener entre 3 y 30 letras, números o guiones bajos",
    );
  }
  if (!fullName.value.trim() || fullName.value.length > 64) {
    return toast.error("El nombre completo debe tener entre 1 y 64 caracteres");
  }
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email.value)) {
    return toast.error("Introduce un email válido");
  }
  if (password.value.length < 8) {
    return toast.error("La contraseña debe tener al menos 8 caracteres");
  }
  if (new TextEncoder().encode(password.value).length > 72) {
    return toast.error("La contraseña es demasiado larga");
  }
  if (password.value !== repeat.value) {
    return toast.error("Las contraseñas no coinciden");
  }

  loading.value = true;
  try {
    await axios.post("/api/users/", {
      username: username.value,
      full_name: fullName.value,
      email: email.value,
      password: password.value,
    });
    let authenticated = false;
    try {
      authenticated = Boolean(
        (await login(username.value, password.value)) && (await refreshToken()),
      );
    } catch {
      // La cuenta ya existe; permitir iniciar sesión manualmente.
    }
    if (authenticated) {
      await router.push("/");
    } else {
      toast.info("Cuenta creada. Inicia sesión");
      await router.push("/login");
    }
  } catch (error) {
    const detail =
      axios.isAxiosError(error) && error.response?.status === 409
        ? error.response.data?.detail
        : "";
    toast.error(
      detail === "Username already exists"
        ? "Ese usuario ya existe"
        : detail === "Email already exists"
          ? "Ese email ya está registrado"
          : "No se pudo crear la cuenta",
    );
  } finally {
    loading.value = false;
  }
}
</script>

<template>
  <div class="auth-layout">
    <aside class="auth-intro">
      <p class="eyebrow">UN NUEVO PUNTO DE ENCUENTRO</p>
      <h2>Haz sitio<br />a nuevas ideas.</h2>
      <p>Crea tu cuenta y empieza a compartir tu manera de ver el mundo.</p>
      <div class="ornament" aria-hidden="true">✳</div>
    </aside>
    <div class="page-card auth-card">
      <h1 class="page-title">Crear cuenta</h1>
      <p class="page-subtitle">Tu próxima conversación empieza aquí.</p>
      <form @submit.prevent="register" novalidate>
        <label for="reg-user" class="form-label fw-semibold">Usuario</label>
        <input
          id="reg-user"
          v-model="username"
          class="form-control"
          autocomplete="username"
        />

        <label for="reg-name" class="form-label fw-semibold mt-3"
          >Nombre completo</label
        >
        <input
          id="reg-name"
          v-model="fullName"
          class="form-control"
          autocomplete="name"
        />

        <label for="reg-email" class="form-label fw-semibold mt-3">Email</label>
        <input
          id="reg-email"
          v-model="email"
          type="email"
          class="form-control"
          autocomplete="email"
        />

        <label for="reg-password" class="form-label fw-semibold mt-3"
          >Contraseña</label
        >
        <input
          id="reg-password"
          v-model="password"
          type="password"
          class="form-control"
          autocomplete="new-password"
        />

        <label for="reg-repeat" class="form-label fw-semibold mt-3"
          >Repetir contraseña</label
        >
        <input
          id="reg-repeat"
          v-model="repeat"
          type="password"
          class="form-control"
          autocomplete="new-password"
        />

        <button class="btn btn-primary w-100 mt-4" :disabled="loading">
          {{ loading ? "Registrando..." : "Registrarse" }}
        </button>
      </form>
      <p class="auth-switch">
        ¿Ya tienes cuenta? <RouterLink to="/login">Inicia sesión</RouterLink>
      </p>
    </div>
  </div>
</template>

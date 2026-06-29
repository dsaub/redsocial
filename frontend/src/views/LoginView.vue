<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuth } from '@/stores/auth'
import { login, refreshToken } from '@/globals'
import { useToastStore } from '@/stores/toast'

const router = useRouter()
const { isAuthenticated } = useAuth()
const toast = useToastStore()
const username = ref('')
const password = ref('')
const isLoading = ref(false)

if (isAuthenticated.value) router.push('/')

async function executeLogin() {
  isLoading.value = true
  try {
    const ok = await login(username.value, password.value)
    if (ok) {
      await refreshToken()
      if (isAuthenticated.value) router.push('/')
    } else {
      toast.error('Usuario o contrasena incorrectos')
    }
  } finally {
    isLoading.value = false
  }
}
</script>

<template>
  <div class="login-page">
    <div class="page-card login-card">
      <h1 class="page-title">Iniciar sesion</h1>
      <p class="page-subtitle">Accede a tu cuenta</p>
      <form @submit.prevent="executeLogin">
        <label class="form-label fw-semibold" for="username">Usuario</label>
        <input id="username" v-model="username" type="text" class="form-control" placeholder="Tu usuario" />

        <label class="form-label fw-semibold mt-3" for="password">Contrasena</label>
        <input id="password" v-model="password" type="password" class="form-control" placeholder="Tu contrasena" />

        <button class="btn btn-primary w-100 mt-4" type="submit" :disabled="isLoading">
          {{ isLoading ? 'Entrando...' : 'Iniciar sesion' }}
        </button>
      </form>
    </div>
  </div>
</template>

<style scoped>
.login-page {
  display: flex;
  justify-content: center;
  padding-top: 3rem;
}

.login-card {
  width: 100%;
  max-width: 400px;
}
</style>

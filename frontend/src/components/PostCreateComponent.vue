<script lang="ts" setup>
import { ref } from 'vue'
import axios from 'axios'
import { useAuth } from '@/stores/auth'
import { useToastStore } from '@/stores/toast'

const { isAuthenticated } = useAuth()
const toast = useToastStore()
const title = ref('')
const body = ref('')

async function publish() {
  if (!isAuthenticated.value) return
  const token = localStorage.getItem('access_token')
  try {
    await axios.post('/api/post', { title: title.value, body: body.value }, {
      headers: { Authorization: `Bearer ${token}` }
    })
    toast.success('Publicacion creada')
    title.value = ''
    body.value = ''
  } catch {
    toast.error('Error al publicar')
  }
}
</script>

<template>
  <div class="create-card">
    <h2 class="create-title">Crear publicacion</h2>
    <input v-model="title" type="text" class="form-control" placeholder="Titulo..." />
    <textarea v-model="body" class="form-control create-textarea" placeholder="Escribe algo..." rows="3" />
    <div class="create-footer">
      <button class="btn btn-primary" @click="publish">Publicar</button>
    </div>
  </div>
</template>

<style scoped>
.create-card {
  background: var(--c-surface);
  border-radius: var(--r);
  border: 1px solid var(--c-border);
  padding: 1.25rem 1.5rem;
  margin-bottom: 1.5rem;
}

.create-title {
  font-size: 1.1rem;
  font-weight: 700;
  margin: 0 0 .875rem;
}

.create-textarea {
  margin-top: .625rem;
  resize: vertical;
  min-height: 80px;
}

.create-footer {
  display: flex;
  justify-content: flex-end;
  margin-top: .75rem;
}
</style>

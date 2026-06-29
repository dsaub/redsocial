<script setup lang="ts">
import Modal from './Modal.vue'
import axios from 'axios'
import { ref } from 'vue'
import { useAuth } from '@/stores/auth'
import { useToastStore } from '@/stores/toast'

const toast = useToastStore()
const { isAuthenticated, user } = useAuth()
const uploadAvatar = ref(null)
const base64 = ref('')

async function guardar() {
  if (!isAuthenticated.value) return
  toast.info('Subiendo...')
  const token = localStorage.getItem('access_token')
  const config = { headers: { Authorization: `Bearer ${token}` } }
  try {
    const { data } = await axios.post('/api/images/upload', { base64_string: base64.value }, config)
    await axios.post('/api/users/set-avatar', { user_id: user.value.id, image_id: data.image_id }, config)
    uploadAvatar.value.close()
    toast.success('Avatar actualizado')
  } catch (e) {
    const detail = e.response?.data?.detail
      if (detail) detail.forEach((d) => toast.error(d.msg))
  }
}

function onFileSelected(event: Event) {
  const file = (event.target as HTMLInputElement).files?.[0]
  if (!file) return
  toast.info('Procesando...')
  const reader = new FileReader()
  reader.onload = () => {
    base64.value = reader.result as string
    toast.success('Archivo listo')
  }
  reader.readAsDataURL(file)
}
</script>

<template>
  <button v-if="isAuthenticated" class="btn btn-outline-secondary" @click="uploadAvatar.open()">
    Cambiar avatar
  </button>
  <Modal ref="uploadAvatar" title="Subir avatar">
    <input type="file" class="form-control" @change="onFileSelected" />
    <template #footer>
      <button class="btn btn-primary" @click="guardar">Guardar</button>
    </template>
  </Modal>
</template>

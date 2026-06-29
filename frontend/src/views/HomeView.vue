<script setup lang="ts">
import { onMounted, ref } from 'vue'
import type { Post, PostPage } from '@/datatypes'
import axios from 'axios'
import { useAuth } from '@/stores/auth'
import Loader from '@/components/Loader.vue'
import PostCreateComponent from '@/components/PostCreateComponent.vue'
import PostComponent from '@/components/PostComponent.vue'

const { isAuthenticated } = useAuth()
const loading = ref(true)
const posts = ref<Post[]>([])
const empty = ref(false)

onMounted(async () => {
  if (isAuthenticated.value) {
    try {
      const token = localStorage.getItem('access_token')
      const { data } = await axios.get<PostPage>('/api/post?page=1', {
        headers: { Authorization: `Bearer ${token}` }
      })
      posts.value = data.posts
      empty.value = data.posts.length === 0
    } catch (e) {
      console.error(e)
    }
  }
  loading.value = false
})
</script>

<template>
  <div v-if="loading" class="feed-state">
    <Loader />
  </div>

  <div v-else-if="!isAuthenticated" class="feed-state">
    <div class="page-card" style="text-align:center">
      <h1 class="page-title">Bienvenido a RedSocial</h1>
      <p class="page-subtitle">Inicia sesion para ver publicaciones</p>
      <RouterLink to="/login" class="btn btn-primary">Iniciar sesion</RouterLink>
    </div>
  </div>

  <template v-else>
    <PostCreateComponent />
    <h2 style="font-size:1.15rem;font-weight:700;margin:1.25rem 0 .75rem">Publicaciones recientes</h2>
    <p v-if="empty" style="color:var(--c-text2);text-align:center;padding:2rem">No hay publicaciones todavia</p>
    <div v-else class="post-list">
      <PostComponent v-for="post in posts" :key="post.id" :post="post" />
    </div>
  </template>
</template>

<style scoped>
.feed-state { padding-top: 2rem; }
.post-list { display: flex; flex-direction: column; gap: .75rem; }
</style>

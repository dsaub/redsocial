<script setup lang="ts">
import { onUnmounted, ref, watch } from "vue";
import type { Post, PostPage } from "@/datatypes";
import axios from "axios";
import { authHeaders } from "@/globals";
import { useAuth } from "@/stores/auth";
import PostCreateComponent from "@/components/PostCreateComponent.vue";
import PostComponent from "@/components/PostComponent.vue";
const { isAuthenticated, user } = useAuth();
const loading = ref(false);
const posts = ref<Post[]>([]);
const error = ref("");
const page = ref(0);
const last = ref(true);
let revision = 0;
let controller: AbortController | undefined;
let pendingPosts: Post[] = [];
function invalidate() {
  revision++;
  controller?.abort();
  loading.value = false;
}
function unique(items: Post[]) {
  return [...new Map(items.map((item) => [item.id, item])).values()];
}
async function load(next = 1) {
  if (!isAuthenticated.value) return;
  invalidate();
  const request = revision;
  controller = new AbortController();
  loading.value = true;
  error.value = "";
  try {
    const { data } = await axios.get<PostPage>(`/api/post?page=${next}`, {
      headers: authHeaders(),
      signal: controller.signal,
    });
    if (request !== revision || !isAuthenticated.value) return;
    pendingPosts = pendingPosts.filter(
      (post) => !data.posts.some((item) => item.id === post.id),
    );
    posts.value = unique(
      next === 1
        ? [...pendingPosts, ...data.posts]
        : [...posts.value, ...data.posts],
    );
    page.value = data.page;
    last.value = data.is_last_page;
  } catch (err) {
    if (request === revision && !axios.isCancel(err))
      error.value =
        "Las publicaciones no se han podido cargar. Inténtalo de nuevo.";
  } finally {
    if (request === revision) loading.value = false;
  }
}
function onCreated(post: Post) {
  invalidate();
  pendingPosts = unique([post, ...pendingPosts]);
  posts.value = unique([post, ...posts.value]);
  // Restart pagination after insertion; stale requests cannot replace the new post.
  page.value = 0;
  last.value = true;
  void load(1);
}
watch(
  () => (isAuthenticated.value ? user.value?.id : undefined),
  (id) => {
    invalidate();
    posts.value = [];
    pendingPosts = [];
    page.value = 0;
    last.value = true;
    error.value = "";
    if (id !== undefined) void load();
  },
  { immediate: true, flush: "sync" },
);
onUnmounted(invalidate);
</script>
<template>
  <template v-if="!isAuthenticated">
    <section class="welcome-hero">
      <p class="eyebrow">LA VIDA ES MEJOR EN COMUNIDAD</p>
      <h1>Las buenas ideas<br />empiezan con un <em>hola.</em></h1>
      <p class="hero-description">
        Un espacio para compartir lo que te mueve, descubrir otras miradas y
        sentirte parte de la conversación.
      </p>
      <div class="hero-actions">
        <RouterLink to="/register" class="btn btn-primary"
          >Encuentra tu lugar <span aria-hidden="true">↗</span></RouterLink
        ><RouterLink to="/login" class="text-link"
          >Ya tengo cuenta →</RouterLink
        >
      </div>
      <div class="welcome-note">
        <span aria-hidden="true">✳</span>
        <p>
          Personas, ideas y conversaciones.<br /><strong
            >Todo empieza contigo.</strong
          >
        </p>
      </div>
    </section>
  </template>
  <div v-else class="community-layout">
    <div class="community-main">
      <section class="feed-intro">
        <p class="eyebrow">TU PUNTO DE ENCUENTRO</p>
        <h1>
          Hola, {{ user?.full_name || user?.username
          }}<span class="warm-dot">.</span>
        </h1>
        <p>Qué bien tenerte por aquí. ¿Qué compartimos hoy?</p>
      </section>
      <PostCreateComponent @created="onCreated" />
      <div class="section-heading">
        <h2>Publicaciones recientes</h2>
        <span>La conversación continúa</span>
      </div>
      <div v-if="error" class="feed-message" role="alert">
        <p>{{ error }}</p>
        <button
          class="btn btn-outline-secondary"
          @click="load(page === 0 ? 1 : page + 1)"
        >
          Reintentar
        </button>
      </div>
      <p v-if="loading" class="feed-message" role="status">
        Cargando publicaciones…
      </p>
      <div v-if="!loading && !error && posts.length === 0" class="empty-state">
        <span aria-hidden="true">✳</span>
        <h3>La primera palabra puede ser tuya.</h3>
        <p>Aún no hay publicaciones. Comparte algo y abre la conversación.</p>
      </div>
      <div class="post-list">
        <PostComponent v-for="post in posts" :key="post.id" :post="post" />
      </div>
      <div v-if="!last && !error" class="load-more">
        <button
          class="btn btn-outline-secondary"
          :disabled="loading"
          @click="load(page + 1)"
        >
          {{ loading ? "Cargando…" : "Cargar más publicaciones" }}
        </button>
      </div>
    </div>
    <aside class="community-aside">
      <p class="eyebrow">HECHO PARA COMPARTIR</p>
      <h2>Muchas miradas.<br />Un mismo lugar.</h2>
      <p>Las pequeñas historias también merecen ser contadas.</p>
      <div class="aside-flower" aria-hidden="true">✳</div>
      <div class="aside-bottom">
        Haz espacio para otras ideas.<br />Escucha, comparte y conecta.
      </div>
      <RouterLink to="/perfil" class="text-link"
        >Tu rincón personal →</RouterLink
      >
    </aside>
  </div>
</template>

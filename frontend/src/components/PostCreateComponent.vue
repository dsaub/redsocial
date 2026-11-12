<script lang="ts" setup>
import { ref } from "vue";
import axios from "axios";
import type { Post } from "@/datatypes";
import { authHeaders } from "@/globals";
import { useAuth } from "@/stores/auth";
import { useToastStore } from "@/stores/toast";
import UserAvatar from "./UserAvatar.vue";
const emit = defineEmits<{ created: [post: Post] }>();
const { isAuthenticated, user } = useAuth();
const toast = useToastStore();
const title = ref("");
const body = ref("");
const sending = ref(false);
const error = ref("");
async function publish() {
  if (
    !isAuthenticated.value ||
    sending.value ||
    !title.value.trim() ||
    !body.value.trim()
  )
    return;
  const session = user.value?.id;
  sending.value = true;
  error.value = "";
  try {
    const { data } = await axios.post<Post>(
      "/api/post",
      { title: title.value.trim(), body: body.value.trim() },
      { headers: authHeaders() },
    );
    if (!isAuthenticated.value || session !== user.value?.id) return;
    emit("created", data);
    toast.success("Publicación creada");
    title.value = "";
    body.value = "";
  } catch {
    error.value =
      "No se pudo publicar. Tu texto sigue aquí; inténtalo de nuevo.";
  } finally {
    sending.value = false;
  }
}
</script>
<template>
  <section class="create-card" aria-labelledby="create-heading">
    <div class="composer-heading">
      <UserAvatar :src="user?.avatar_url" :name="user?.full_name" />
      <div>
        <h2 id="create-heading">Comparte algo con la comunidad</h2>
        <p>Una idea, una pregunta, un pequeño descubrimiento.</p>
      </div>
    </div>
    <form @submit.prevent="publish">
      <label for="post-title" class="form-label">Título</label>
      <input
        id="post-title"
        v-model="title"
        required
        class="form-control"
        placeholder="¿Qué tienes en mente?"
        :disabled="sending"
      />
      <label for="post-body" class="form-label mt-3">Tu publicación</label>
      <textarea
        id="post-body"
        v-model="body"
        required
        class="form-control create-textarea"
        placeholder="Aquí empieza la conversación…"
        rows="3"
        :disabled="sending"
      />
      <p v-if="error" class="inline-error" role="alert">{{ error }}</p>
      <div class="create-footer">
        <span>Tu voz tiene un lugar aquí.</span
        ><button
          class="btn btn-primary"
          type="submit"
          :disabled="sending || !title.trim() || !body.trim()"
        >
          {{ sending ? "Publicando…" : "Publicar" }}
          <span aria-hidden="true">↗</span>
        </button>
      </div>
    </form>
  </section>
</template>

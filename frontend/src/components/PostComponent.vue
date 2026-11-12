<script lang="ts" setup>
import type { Post } from "@/datatypes";
import UserAvatar from "./UserAvatar.vue";
defineProps<{ post: Post }>();
</script>
<template>
  <article class="post-card" :data-post-id="post.id">
    <div class="post-header">
      <UserAvatar :src="post.user.avatar_url" :name="post.user.full_name" />
      <div class="author-details">
        <strong>{{ post.user.full_name }}</strong
        ><span>@{{ post.user.username }}</span>
      </div>
      <span class="post-kind">{{
        post.responded_to ? "Respuesta" : "Comunidad"
      }}</span>
    </div>
    <h3 class="post-title">{{ post.title }}</h3>
    <p class="post-body">{{ post.body }}</p>
  </article>
</template>

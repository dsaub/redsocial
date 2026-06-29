<script lang="ts" setup>
import type { Post } from '@/datatypes'
defineProps<{ post: Post }>()
</script>

<template>
  <article class="post-card">
    <div class="post-header">
      <RouterLink :to="'/user/' + post.user.username" class="post-author">
        <img :src="post.user.avatar_url" :alt="post.user.full_name" class="post-avatar" />
        <span class="post-name">{{ post.user.full_name }}</span>
      </RouterLink>
    </div>
    <h3 class="post-title">{{ post.title }}</h3>
    <p class="post-body">{{ post.body }}</p>
  </article>
</template>

<style scoped>
.post-card {
  background: var(--c-surface);
  border-radius: var(--r);
  border: 1px solid var(--c-border);
  padding: 1.25rem 1.5rem;
  transition: box-shadow .2s;
}

.post-card:hover { box-shadow: var(--s); }

.post-header { margin-bottom: .75rem; }

.post-author {
  display: inline-flex;
  align-items: center;
  gap: .625rem;
  color: var(--c-text);
  text-decoration: none;
}

.post-author:hover .post-name { text-decoration: underline; }

.post-avatar {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  object-fit: cover;
}

.post-name {
  font-weight: 600;
  font-size: .925rem;
}

.post-title {
  font-size: 1.15rem;
  font-weight: 700;
  margin: 0 0 .5rem;
  color: var(--c-text);
}

.post-body {
  margin: 0;
  color: var(--c-text2);
  line-height: 1.65;
  font-size: .95rem;
}
</style>

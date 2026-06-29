<script setup lang="ts">
import { onMounted, ref, computed, watch } from 'vue'
import { useRouter } from 'vue-router'
import { useAuth } from '@/stores/auth'
import { refreshToken } from '@/globals'
import Loader from '@/components/Loader.vue'
import UploadAvatar from '@/components/UploadAvatar.vue'

const router = useRouter()
const { isAuthenticated, user } = useAuth()
const avatarBuster = ref(Date.now())
const avatarLoading = ref(true)

const avatarSrc = computed(() => {
  if (!user.value?.avatar_url) return ''
  const sep = user.value.avatar_url.includes('?') ? '&' : '?'
  return `${user.value.avatar_url}${sep}t=${avatarBuster.value}`
})

watch(avatarSrc, (v) => { avatarLoading.value = Boolean(v) })

onMounted(async () => {
  if (!isAuthenticated.value) await refreshToken()
  if (!isAuthenticated.value) router.push('/login')
})
</script>

<template>
  <div v-if="!isAuthenticated" />
  <div v-else class="page-card profile-layout">
    <div class="profile-top">
      <div class="avatar-wrap">
        <Loader v-if="avatarLoading" :show-text="false" class="avatar-loader" />
        <img
          :src="avatarSrc"
          alt="Avatar"
          class="profile-avatar"
          :class="{ 'is-loading': avatarLoading }"
          @load="avatarLoading = false"
          @error="avatarLoading = false"
        />
      </div>
      <div class="profile-info">
        <h1 class="profile-name">{{ user?.full_name }}</h1>
        <p class="profile-username">@{{ user?.username }}</p>
      </div>
      <UploadAvatar />
    </div>
    <div v-if="user?.bio" class="profile-bio">
      <p>{{ user.bio }}</p>
    </div>
  </div>
</template>

<style scoped>
.profile-layout { padding: 2rem; }

.profile-top {
  display: flex;
  align-items: center;
  gap: 1.25rem;
  flex-wrap: wrap;
}

.avatar-wrap {
  width: 100px;
  height: 100px;
  position: relative;
  flex-shrink: 0;
}

.profile-avatar {
  width: 100%;
  height: 100%;
  border-radius: 50%;
  object-fit: cover;
  border: 3px solid var(--c-border);
}

.profile-avatar.is-loading { opacity: 0; }

.avatar-loader {
  position: absolute;
  inset: 0;
  display: flex;
  align-items: center;
  justify-content: center;
}

.profile-info { flex: 1; min-width: 0; }

.profile-name {
  font-size: 1.5rem;
  font-weight: 700;
  margin: 0;
}

.profile-username {
  color: var(--c-text2);
  margin: .15rem 0 0;
  font-size: .95rem;
}

.profile-bio {
  margin-top: 1.25rem;
  padding: 1rem;
  background: var(--c-bg);
  border-radius: var(--r-sm);
}

.profile-bio p {
  margin: 0;
  color: var(--c-text2);
  font-size: .9rem;
  line-height: 1.6;
}
</style>

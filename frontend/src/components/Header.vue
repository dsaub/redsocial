<script setup lang="ts">
import { useAuth } from '../stores/auth'
const { isAuthenticated, user } = useAuth()
</script>

<template>
  <header class="app-header">
    <nav class="header-inner">
      <RouterLink to="/" class="header-logo">RedSocial</RouterLink>

      <div class="header-search">
        <svg class="search-icon" viewBox="0 0 20 20" fill="currentColor" width="18" height="18">
          <path fill-rule="evenodd" d="M8 4a4 4 0 100 8 4 4 0 000-8zM2 8a6 6 0 1110.89 3.476l4.817 4.817a1 1 0 01-1.414 1.414l-4.816-4.816A6 6 0 012 8z" clip-rule="evenodd"/>
        </svg>
        <input type="text" placeholder="Buscar..." class="search-input" />
      </div>

      <div class="header-actions">
        <template v-if="!isAuthenticated">
          <RouterLink to="/login" class="btn btn-outline-secondary">Iniciar sesion</RouterLink>
          <RouterLink to="/register" class="btn btn-primary">Registrarse</RouterLink>
        </template>
        <template v-else>
          <RouterLink to="/perfil" class="header-user">
            <img :src="user?.avatar_url" :alt="user?.full_name" class="header-avatar" />
            <span>{{ user?.full_name }}</span>
          </RouterLink>
        </template>
      </div>
    </nav>
  </header>
</template>

<style scoped>
.app-header {
  position: sticky;
  top: 0;
  z-index: 100;
  background: var(--c-surface);
  border-bottom: 1px solid var(--c-border);
  backdrop-filter: blur(8px);
}

.header-inner {
  max-width: 980px;
  margin: 0 auto;
  padding: .75rem 1rem;
  display: flex;
  align-items: center;
  gap: 1rem;
}

.header-logo {
  font-size: 1.35rem;
  font-weight: 800;
  color: var(--c-primary);
  white-space: nowrap;
}

.header-search {
  flex: 1;
  max-width: 360px;
  position: relative;
}

.search-icon {
  position: absolute;
  left: .75rem;
  top: 50%;
  transform: translateY(-50%);
  color: var(--c-text2);
  pointer-events: none;
}

.search-input {
  width: 100%;
  padding: .5rem .875rem .5rem 2.5rem;
  border: 1px solid var(--c-border);
  border-radius: 99px;
  background: var(--c-bg);
  font-size: .9rem;
  outline: none;
  transition: border-color .15s, box-shadow .15s;
}

.search-input:focus {
  border-color: var(--c-primary);
  box-shadow: 0 0 0 3px var(--c-primary-a);
}

.header-actions {
  display: flex;
  align-items: center;
  gap: .5rem;
  margin-left: auto;
}

.header-user {
  display: flex;
  align-items: center;
  gap: .5rem;
  color: var(--c-text);
  font-weight: 500;
  font-size: .9rem;
  text-decoration: none;
  padding: .25rem .5rem;
  border-radius: 99px;
  transition: background .15s;
}

.header-user:hover {
  background: var(--c-bg);
  color: var(--c-text);
}

.header-avatar {
  width: 34px;
  height: 34px;
  border-radius: 50%;
  object-fit: cover;
}
</style>

<script setup lang="ts">
import { useAuth } from "../stores/auth";
import UserAvatar from "./UserAvatar.vue";
import { useRouter } from "vue-router";
const { isAuthenticated, user, logout } = useAuth();
const router = useRouter();
function signOut() {
  logout();
  router.push("/");
}
</script>
<template>
  <a class="skip-link" href="#main">Saltar al contenido</a>
  <header class="app-header">
    <nav class="header-inner" aria-label="Navegación principal">
      <RouterLink to="/" class="header-logo" aria-label="RedSocial, inicio"
        ><span class="brand-mark" aria-hidden="true">r.</span>
        RedSocial</RouterLink
      >
      <span class="header-note">Un lugar para encontrarnos.</span>
      <div class="header-actions">
        <template v-if="!isAuthenticated">
          <RouterLink to="/login" class="header-link">Entrar</RouterLink>
          <RouterLink to="/register" class="btn btn-primary"
            >Crear cuenta</RouterLink
          >
        </template>
        <template v-else>
          <RouterLink
            to="/"
            class="header-link home-link"
            active-class=""
            exact-active-class="current"
            >Comunidad</RouterLink
          >
          <RouterLink to="/perfil" class="header-user" aria-label="Mi perfil"
            ><UserAvatar
              :src="user?.avatar_url"
              :name="user?.full_name"
              :size="34"
            /><span>Mi perfil</span></RouterLink
          >
          <button class="header-link logout-button" @click="signOut">
            Salir
          </button>
        </template>
      </div>
    </nav>
  </header>
</template>

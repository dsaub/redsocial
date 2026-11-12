<script setup lang="ts">
import { onMounted, ref } from "vue";
import { useRouter } from "vue-router";
import { useAuth } from "@/stores/auth";
import { authHeaders, refreshToken } from "@/globals";
import axios from "axios";
import { useToastStore } from "@/stores/toast";
import UserAvatar from "@/components/UserAvatar.vue";
import UploadAvatar from "@/components/UploadAvatar.vue";

const router = useRouter();
const toast = useToastStore();
const code = ref("");
const claiming = ref(false);

async function claimAdmin() {
  if (!code.value.trim() || claiming.value) {
    return;
  }
  claiming.value = true;
  try {
    await axios.post(
      "/api/users/me/claim-admin",
      { code: code.value },
      {
        headers: authHeaders(),
      },
    );
    toast.success("Código canjeado correctamente");
    code.value = "";
  } catch (error) {
    toast.error(
      axios.isAxiosError(error) && error.response?.status === 403
        ? "Código no válido"
        : "No se pudo canjear el código",
    );
    return;
  } finally {
    claiming.value = false;
  }
  await refreshToken();
}

const { isAuthenticated, user } = useAuth();
onMounted(async () => {
  if (!isAuthenticated.value) await refreshToken();
  if (!isAuthenticated.value) router.push("/login");
});
</script>

<template>
  <div v-if="isAuthenticated" class="profile-page">
    <p class="eyebrow">TU RINCÓN PERSONAL</p>
    <div class="page-card profile-layout">
      <div class="profile-banner">CADA PERSONA, UNA HISTORIA</div>
      <div class="profile-content">
        <div class="profile-top">
          <UserAvatar
            :src="user?.avatar_url"
            :name="user?.full_name"
            :size="100"
          />
          <div class="profile-info">
            <h1 class="profile-name">{{ user?.full_name }}</h1>
            <p class="profile-username">@{{ user?.username }}</p>
          </div>
          <UploadAvatar />
        </div>
        <div v-if="user?.bio" class="profile-bio">
          <p>{{ user.bio }}</p>
        </div>
        <p v-if="user?.email" class="profile-email">
          {{ user.email }} · Solo visible para ti
        </p>
        <section class="profile-settings">
          <h2>Administración</h2>
          <div v-if="user?.is_superuser" class="alert alert-success">
            Eres administrador del sitio
          </div>
          <form v-else @submit.prevent="claimAdmin">
            <label for="admin-code" class="form-label"
              >Código de administrador</label
            >
            <input id="admin-code" v-model="code" class="form-control" />
            <div class="form-text">
              Si tienes un código de administrador, puedes canjearlo aquí.
            </div>
            <button
              class="btn btn-primary mt-3"
              :disabled="claiming || !code.trim()"
            >
              {{ claiming ? "Canjeando…" : "Canjear código" }}
            </button>
          </form>
        </section>
      </div>
    </div>
  </div>
</template>

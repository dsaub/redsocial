import { createRouter, createWebHistory } from 'vue-router';
import HomeView from '@/views/HomeView.vue';
import { useAuth } from '@/stores/auth';
import RegisterView from '@/views/RegisterView.vue';
import LoginView from '@/views/LoginView.vue';
import ProfileView from '@/views/ProfileView.vue';
import DevView from '@/views/DevView.vue';


const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      component: HomeView
    },
    { path: '/register', component: RegisterView, beforeEnter: () => useAuth().isAuthenticated.value ? '/' : true },
    {
      path: '/login',
      component: LoginView
    },
    {
      path: '/perfil',
      component: ProfileView
    },
    {
      path: '/debug',
      component: DevView
    }
  ],
});

export default router;

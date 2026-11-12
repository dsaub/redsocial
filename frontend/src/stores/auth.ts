import { ref } from "vue";
import type { User } from "../datatypes";
const isAuthenticated = ref(false);
const user = ref<User>();

export function useAuth() {
  const login = (userData: User) => {
    user.value = userData;
    isAuthenticated.value = true;
  };

  const logout = () => {
    localStorage.removeItem("access_token");
    isAuthenticated.value = false;
    user.value = undefined;
  };

  return {
    isAuthenticated,
    user,
    login,
    logout,
  };
}

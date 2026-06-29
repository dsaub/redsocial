import { ref } from 'vue';
import type { User } from '../datatypes';
const isAuthenticated = ref(false);
const user = ref<User>();

export function useAuth() {
    const login = (userData: User) => {
        isAuthenticated.value = true;
        user.value = userData;
    }

    const logout = () => {
        isAuthenticated.value = false;
        user.value = undefined;
    }

    return {
        isAuthenticated,
        user,
        login,
        logout
    }
}
import axios from "axios";
import { useAuth } from "./stores/auth";
import type { User } from '@/datatypes';

export async function login(username: string, password: string) {
    try {
        const response = await axios({
            method: 'post',
            url: '/api/login/',
            data: {
                username: username,
                password: password,
            },
        });
        const token = response.data.access_token;
        localStorage.setItem("access_token", token);
        return true;
    } catch (e) {
        console.error("Login error:", e);
        return false
    }
}

export async function refreshToken() {
    const { isAuthenticated, user } = useAuth();
    const token = localStorage.getItem("access_token");
    if (token != null) {
        try {
            const response = await axios({
                method: 'GET',
                url: '/api/users/me',
                headers: {
                    Authorization: `Bearer ${token}`
                }
            });
            const data = response.data;

            user.value = {
                id: data.id,
                username: data.username,
                email: data.email,
                full_name: data.full_name,
                bio: data.bio,
                avatar_url: data.avatar_url,
                created_at: data.created_at
            };
            isAuthenticated.value = true;
            return true;
        } catch (e) {
            console.error("Refresh token error:", e);
            isAuthenticated.value = false;
            user.value = undefined;
            return false;
        }
    }
}

export function sleep(ms: number) {
  return new Promise(resolve => setTimeout(resolve, ms))
}


export type User = {
    is_staff: boolean;
    is_superuser: boolean;
    id: number;
    username: string;
    email?: string;
    full_name: string;
    bio: string;
    avatar_url: string;
    created_at: string;
}

export type Post = {
    id: number;
    title: string;
    body: string;
    is_post: boolean;
    responded_to: Post | null;
    user: User;
}

export type PostPage = {
    posts: Post[],
    page: number,
    items_per_page: number,
    is_last_page: boolean,
    total_items: number,
    total_pages: number
}
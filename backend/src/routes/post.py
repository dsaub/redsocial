from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from ..auth.dependencies import get_current_user
from ..models import User, Post
from ..database import engine
from ..pmodels import PostSchema, PaginatedPosts, CreatePostSchema

router = APIRouter(prefix="/api/post", tags=["Publicaciones"])

@router.get("")
async def get_posts(
    page: int = Query(1, ge=1),
    user: User = Depends(get_current_user),
) -> PaginatedPosts:
    posts: list[PostSchema] = []
    items_per_page = 10

    async with AsyncSession(engine) as session:
        count_result = await session.execute(select(func.count()).select_from(Post))
        total_items = count_result.scalar() or 0

        query = (
            select(Post)
            .options(
                selectinload(Post.user).selectinload(User.avatar),
                selectinload(Post.responded_to).selectinload(Post.user).selectinload(User.avatar),
            )
            .order_by(Post.id.desc())
            .limit(items_per_page)
            .offset(items_per_page * (page - 1))
        )

        result = await session.execute(query)

        for post in result.scalars().all():
            posts.append(PostSchema.model_validate(post))

    total_pages = (total_items + items_per_page - 1) // items_per_page

    if total_pages > 0 and page > total_pages:
        raise HTTPException(status_code=404, detail="Page not found")

    return PaginatedPosts(
        posts=posts,
        page=page,
        total_pages=total_pages,
        total_items=total_items,
        is_last_page=page >= total_pages,
    )

@router.get("/by-user/{user_id}")
async def get_posts_by_user(user_id: int, page: int = Query(1, ge=1), user: User = Depends(get_current_user)) -> PaginatedPosts:
    posts: list[PostSchema] = []
    items_per_page = 10
    async with AsyncSession(engine) as session:
        count_result = await session.execute(
            select(func.count()).select_from(Post).where(Post.user_id == user_id)
        )
        total_items = count_result.scalar() or 0

        query = (
            select(Post)
            .options(
                selectinload(Post.user).selectinload(User.avatar),
                selectinload(Post.responded_to).selectinload(Post.user).selectinload(User.avatar),
            )
            .where(Post.user_id == user_id)
            .order_by(Post.id.desc())
            .limit(items_per_page)
            .offset(items_per_page * (page - 1))
        )
        result = await session.execute(query)
        for post in result.scalars().all():
            posts.append(PostSchema.model_validate(post))

    total_pages = (total_items + items_per_page - 1) // items_per_page

    if total_pages > 0 and page > total_pages:
        raise HTTPException(status_code=404, detail="Page not found")

    return PaginatedPosts(
        posts=posts,
        page=page,
        total_pages=total_pages,
        total_items=total_items,
        is_last_page=page >= total_pages,
    )
@router.post("")
async def create_post(
    data: CreatePostSchema,
    user: User = Depends(get_current_user),
) -> PostSchema:
    post = Post(title=data.title, body=data.body, user_id=user.id, responded_to_id=data.responded_to)
    async with AsyncSession(engine) as session:
        if data.responded_to is not None:
            parent = await session.get(Post, data.responded_to)
            if parent is None:
                raise HTTPException(status_code=404, detail="Post to respond to not found")
        session.add(post)
        await session.commit()
        await session.refresh(post)
        post_with_user = await session.get(
            Post, post.id,
            options=[
                selectinload(Post.user).selectinload(User.avatar),
                selectinload(Post.responded_to).selectinload(Post.user).selectinload(User.avatar),
            ],
        )
        return PostSchema.model_validate(post_with_user)


@router.get("/{post_id}")
async def get_post(post_id: int, user: User = Depends(get_current_user)) -> PostSchema:
    async with AsyncSession(engine) as session:
        post = await session.get(
            Post, post_id,
            options=[
                selectinload(Post.user).selectinload(User.avatar),
                selectinload(Post.responded_to).selectinload(Post.user).selectinload(User.avatar),
            ],
        )
        if post is None:
            raise HTTPException(status_code=404, detail="Post not found")
        return PostSchema.model_validate(post)

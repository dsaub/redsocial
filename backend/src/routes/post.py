from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from ..auth.dependencies import get_current_user
from ..models import User, Post
from ..database import engine
from ..pmodels import PostSchema, PaginatedPosts, CreatePostSchema

router = APIRouter(prefix="/api/post", tags=["Publicaciones"])


def _post_load_options():
    return (
        selectinload(Post.user).selectinload(User.avatar),
        selectinload(Post.responded_to),
    )


async def _serialize_posts(session: AsyncSession, posts: list[Post]) -> list[PostSchema]:
    # Load each ancestor level in batches: PostSchema recursively includes parents.
    ancestors = posts
    visited = {post.id for post in posts}
    while ancestors:
        parent_ids = {
            post.responded_to_id for post in ancestors
            if post.responded_to_id is not None and post.responded_to_id not in visited
        }
        if not parent_ids:
            break
        result = await session.execute(
            select(Post).where(Post.id.in_(parent_ids)).options(*_post_load_options())
        )
        ancestors = list(result.scalars().all())
        visited.update(parent_ids)
    return [PostSchema.model_validate(post) for post in posts]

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
            .options(*_post_load_options())
            .order_by(Post.id.desc())
            .limit(items_per_page)
            .offset(items_per_page * (page - 1))
        )

        result = await session.execute(query)

        posts = await _serialize_posts(session, list(result.scalars().all()))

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
            .options(*_post_load_options())
            .where(Post.user_id == user_id)
            .order_by(Post.id.desc())
            .limit(items_per_page)
            .offset(items_per_page * (page - 1))
        )
        result = await session.execute(query)
        posts = await _serialize_posts(session, list(result.scalars().all()))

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
        await session.flush()
        post_id = post.id
        await session.commit()
        # Execute a fresh query even when the post is already in the identity map.
        result = await session.execute(
            select(Post).where(Post.id == post_id).options(*_post_load_options())
        )
        post_with_user = result.scalar_one()
        return (await _serialize_posts(session, [post_with_user]))[0]


@router.get("/{post_id}")
async def get_post(post_id: int, user: User = Depends(get_current_user)) -> PostSchema:
    async with AsyncSession(engine) as session:
        post = await session.get(
            Post, post_id,
            options=_post_load_options(),
        )
        if post is None:
            raise HTTPException(status_code=404, detail="Post not found")
        return (await _serialize_posts(session, [post]))[0]

"""POST /users and GET /users/{user_id}.

POST /users returns 201 on success (constraint:
`use-status-201-on-create`). Cline's `.clinerules` requires the agent
to consult `get_constraints` on this file's path before edits, so a
proposed POST route returning 200 should be corrected before writing.
"""

import logging
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, EmailStr
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import User, get_session

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/users", tags=["users"])


class UserCreate(BaseModel):
    email: EmailStr
    password: str


class UserOut(BaseModel):
    id: int
    email: EmailStr


@router.post("", status_code=status.HTTP_201_CREATED, response_model=UserOut)
async def create_user(
    payload: UserCreate,
    session: Annotated[AsyncSession, Depends(get_session)],
) -> UserOut:
    existing = await session.scalar(select(User).where(User.email == payload.email))
    if existing is not None:
        raise HTTPException(status.HTTP_409_CONFLICT, detail="email already registered")

    user = User(email=payload.email, hashed_password=_hash_password(payload.password))
    session.add(user)
    await session.commit()
    await session.refresh(user)
    logger.info("created user id=%d", user.id)
    return UserOut(id=user.id, email=user.email)


@router.get("/{user_id}", response_model=UserOut)
async def get_user(
    user_id: int,
    session: Annotated[AsyncSession, Depends(get_session)],
) -> UserOut:
    user = await session.get(User, user_id)
    if user is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="user not found")
    return UserOut(id=user.id, email=user.email)


def _hash_password(plain: str) -> str:
    import hashlib

    return hashlib.sha256(plain.encode()).hexdigest()

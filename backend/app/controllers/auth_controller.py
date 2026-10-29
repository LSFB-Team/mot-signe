from typing import Annotated
from fastapi import APIRouter, HTTPException, status, Depends

from app.database import AsyncSession, get_session
from app.schemas import GenerateAccessTokenSchema, TokenSchema
from app.services.authentication_service import authenticate_user, create_access_token


router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/generate/access_token")
async def generate_access_token(
    data: GenerateAccessTokenSchema,
    session: Annotated[AsyncSession, Depends(get_session)],
) -> TokenSchema:
    user = await authenticate_user(data.username_or_email, data.password, session)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username/email or password.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return TokenSchema(
        access_token=create_access_token(data={"sub": user.id}), token_type="access"
    )

from datetime import timedelta, datetime, timezone
from typing import Annotated

from fastapi import HTTPException, status
from fastapi.params import Depends
from jose import JWTError, jwt

from app.config import settings
from app.database import AsyncSession, get_session
from app.security import (
    verify_hash,
    get_hash,
    oauth2_scheme,
    oauth2_optional_scheme,
)
from app.services.user_service import (
    get_user_from_id,
    get_user_from_username_or_email,
    filter_user_sensitive_data,
    validate_user_account,
)
from app.schemas.auth_schema import TokenDataSchema
from app.exceptions import UserNotFoundException


async def authenticate_user(
    username_or_email: str, password: str, session: AsyncSession
):
    user = await get_user_from_username_or_email(
        username_or_email, session, with_sensitive_data=True
    )
    if not user:
        return False
    if not verify_hash(password, user.hashed_password):
        return False
    if not user.email_verified:
        return False
    return filter_user_sensitive_data(user)


def create_access_token(data: dict, expires_delta: timedelta | None = None):
    to_encode = data.copy()
    if not expires_delta:
        expires_delta = timedelta(days=2)
    expire = datetime.now(timezone.utc) + expires_delta
    to_encode.update({"exp": expire, "type": "access"})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt


async def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)],
    db_session: Annotated[AsyncSession, Depends(get_session)],
):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid authentication credentials.",
        headers={"WWW-Authenticate": "Bearer"},
    )
    if token is None:
        raise credentials_exception
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])

        if payload.get("type") != "access":
            raise credentials_exception

        user_id: str = payload.get("sub")
        if user_id is None:
            raise credentials_exception
        token_data = TokenDataSchema(user_id=user_id)
    except JWTError:
        raise credentials_exception
    user = await get_user_from_id(token_data.user_id, db_session, with_lexicons=True)
    if not user:
        raise credentials_exception
    return user


async def get_current_user_or_none(
    token: Annotated[str, Depends(oauth2_optional_scheme)],
    db_session: Annotated[AsyncSession, Depends(get_session)],
):
    if token is None:
        return None
    return await get_current_user(token, db_session)


async def generate_email_validation_token(
    email: str, expires_delta: timedelta | None = None
) -> str:
    """
    Generates the token sent by email to validate an email address.
    """
    to_encode = {"email": email}

    if not expires_delta:
        expires_delta = timedelta(days=2)
    expire = datetime.now(timezone.utc) + expires_delta
    to_encode.update({"exp": expire, "type": "email_validation"})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)

    return encoded_jwt


async def validate_email(token: str, session: AsyncSession) -> None:
    """
    Marks the account of the email address in the token as validated.

    Raises:
        JWTError: if the token is invalid or expired.
        UserNotFoundException: if no user has this email address.
    """
    payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])

    if payload.get("type") != "email_validation":
        raise JWTError("Invalid token type")

    email: str = payload.get("email")
    if email is None:
        raise JWTError("Invalid token payload")

    await validate_user_account(email, session)


async def generate_reset_password_token(
    email: str, db_session: AsyncSession, expires_delta: timedelta | None = None
) -> str:
    """
    Generates a password reset token. It contains the end of the current password
    hash, so it becomes invalid once the password has changed.

    Raises:
        UserNotFoundException: if no user has this email address.
    """
    user = await get_user_from_username_or_email(
        email, db_session, with_sensitive_data=True
    )
    if not user:
        raise UserNotFoundException("User not found")

    unique_token = user.hashed_password[-5:]
    to_encode = {"unique_token": unique_token, "email": email}

    if not expires_delta:
        expires_delta = timedelta(days=2)
    expire = datetime.now(timezone.utc) + expires_delta
    to_encode.update({"exp": expire, "type": "reset_password"})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)

    return encoded_jwt


async def reset_password(
    token: str, new_password: str, db_session: AsyncSession
) -> None:
    """
    Sets a new password using a token from `generate_reset_password_token`.

    Raises:
        JWTError: if the token is invalid, expired or already used.
        UserNotFoundException: if the user doesn't exist anymore.
    """
    payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])

    if payload.get("type") != "reset_password":
        raise JWTError("Invalid token type")

    unique_token: str = payload.get("unique_token")
    email: str = payload.get("email")
    if unique_token is None or email is None:
        raise JWTError("Invalid token payload")

    user_entity = await get_user_from_username_or_email(
        email, db_session, return_entity=True
    )
    if not user_entity:
        raise UserNotFoundException("User not found")

    if unique_token != user_entity.hashed_password[-5:]:
        raise JWTError("Invalid token")

    user_entity.hashed_password = get_hash(new_password)
    await db_session.commit()

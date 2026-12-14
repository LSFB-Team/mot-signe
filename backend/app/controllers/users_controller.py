import logging
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status, Body

from app.database import AsyncSession, get_session
from app.schemas.user_schema import (
    UserSchema,
    NewUserSchema,
    UpdateUserSchema,
    UpdatePasswordSchema,
)
from app.services.authentication_service import (
    get_current_user,
    generate_email_validation_token,
    validate_email,
    reset_password,
    generate_reset_password_token,
)
from app.services.user_service import (
    create_new_user,
    update_user_info,
    update_user_password,
    get_user_from_username_or_email,
)
from app.services.mail_service import send_mail_validation, send_reset_password_email

from app.exceptions import (
    UserAlreadyExistsException,
    UserNotFoundException,
    EmailAdressAlreadyInUseException,
    OldPasswordDoesNotMatch,
)
from jose import JWTError

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/users", tags=["Users"])


@router.post("/new")
async def new_user_route(
    new_user: NewUserSchema,
    db_session: AsyncSession = Depends(get_session),
) -> UserSchema:
    """
    This endpoints throw three types of exceptions:
        422 if the request body is not valid
        400 if the username is already in use
        406 if the email address is already in use
    """
    try:
        user = await create_new_user(new_user, db_session)

        token = await generate_email_validation_token(user.email)
        try:
            await send_mail_validation(token, user.email)
        except Exception:
            # The account exists: the user can ask for a new validation email.
            logger.exception("Could not send the validation email of user %s.", user.id)
    except UserAlreadyExistsException as err:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=err.message)
    except EmailAdressAlreadyInUseException as err:
        raise HTTPException(
            status_code=status.HTTP_406_NOT_ACCEPTABLE, detail=err.message
        )
    return user


@router.get("/me")
async def my_profile_route(
    current_user: Annotated[UserSchema, Depends(get_current_user)],
) -> UserSchema:
    return current_user


@router.patch("/me")
async def update_my_profile_route(
    updated_user: UpdateUserSchema,
    current_user: Annotated[UserSchema, Depends(get_current_user)],
    db_session: AsyncSession = Depends(get_session),
):
    try:
        updated_user = await update_user_info(current_user.id, updated_user, db_session)
    except UserNotFoundException as err:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=err.message)
    return updated_user


@router.patch("/me/password")
async def update_my_password_route(
    password_schema: UpdatePasswordSchema,
    current_user: Annotated[UserSchema, Depends(get_current_user)],
    db_session: AsyncSession = Depends(get_session),
):
    try:
        updated_user = await update_user_password(
            current_user.id, password_schema, db_session
        )
    except (UserNotFoundException, OldPasswordDoesNotMatch) as err:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=err.message)
    return updated_user


@router.post("/validate_email")
async def validate_email_route(
    token: str = Body(embed=True),
    db_session: AsyncSession = Depends(get_session),
):
    """
    This endpoint validates the email address of a user.
    """
    try:
        await validate_email(token, db_session)
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token.",
        )
    except UserNotFoundException as err:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=err.message)
    return {"message": "Email address validated successfully."}


@router.post("/validate_email/send")
async def send_email_validation_route(
    email: str = Body(embed=True),
    db_session: AsyncSession = Depends(get_session),
):
    """
    This endpoint sends a new email validation token to the user.
    """
    user = await get_user_from_username_or_email(email, db_session)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found.",
        )
    if user.email_verified:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already validated.",
        )
    token = await generate_email_validation_token(user.email)
    await send_mail_validation(token, user.email)
    return {"message": "Email validation sent successfully."}


@router.post("/reset_password/send")
async def send_reset_password_email_route(
    email: str = Body(embed=True),
    db_session: AsyncSession = Depends(get_session),
):
    """
    This endpoint send an email to the user with a link to reset their password.
    """
    try:
        token = await generate_reset_password_token(email, db_session)
        await send_reset_password_email(token, email)

        return {"message": "Reset password email sent successfully."}
    except UserNotFoundException as err:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=err.message)


@router.post("/reset_password")
async def reset_password_route(
    password: str = Body(embed=True),
    token: str = Body(embed=True),
    db_session: AsyncSession = Depends(get_session),
):
    """
    Handle the password reset process.
    """
    try:
        await reset_password(token, password, db_session)
        return {"message": "Password reset successfull."}
    except UserNotFoundException as err:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=err.message)
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token.",
        )

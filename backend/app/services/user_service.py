from uuid import uuid4

from sqlalchemy import or_, select
from sqlalchemy.orm import selectinload

import app.services.lexicon_service as lexicon_service
from app.database import AsyncSession
from app.exceptions import (
    UserNotFoundException,
    OldPasswordDoesNotMatch,
    UserAlreadyExistsException,
    EmailAdressAlreadyInUseException,
    LexiconNotFoundException,
    UnauthorizedLexiconOperationException,
)
from app.models import User, UserToLexicon
from app.schemas import (
    UserSchema,
    UserInDBSchema,
    NewUserSchema,
    UpdateUserSchema,
    UpdatePasswordSchema,
    LexiconMembershipSchema,
    LexiconSchema,
)
from app.security import get_hash
from app.security import verify_hash


def filter_user_sensitive_data(user: UserInDBSchema):
    return UserSchema(
        id=user.id,
        username=user.username,
        email=user.email,
        firstname=user.firstname,
        lastname=user.lastname,
        lexicons=user.lexicons,
        email_verified=user.email_verified,
    )


def get_user_schema_from_entity(
    user_entity: User,
    with_lexicons=False,
    with_sensitive=False,
) -> UserSchema | UserInDBSchema:
    schema_kwargs = dict(
        id=user_entity.id,
        username=user_entity.username,
        email=user_entity.email,
        firstname=user_entity.firstname,
        lastname=user_entity.lastname,
        email_verified=user_entity.email_verified,
    )
    if with_lexicons:
        schema_kwargs["lexicons"] = [
            LexiconMembershipSchema(
                is_admin=lex_membership_data.is_admin,
                is_approved=lex_membership_data.is_approved,
                lexicon=LexiconSchema.model_validate(lex_membership_data.lexicon),
            )
            for lex_membership_data in user_entity.lexicons
        ]
    if with_sensitive:
        schema_kwargs["hashed_password"] = user_entity.hashed_password
        return UserInDBSchema(**schema_kwargs)
    return UserSchema(**schema_kwargs)


async def get_user_from_id(
    user_id: str,
    session: AsyncSession,
    with_lexicons: bool = False,
    with_sensitive_data: bool = False,
) -> UserSchema | UserInDBSchema | None:
    statement = select(User).where(User.id == user_id)
    if with_lexicons:
        statement = statement.options(
            selectinload(User.lexicons).joinedload(UserToLexicon.lexicon)
        )
    user_data = (await session.scalars(statement)).first()
    if not user_data:
        return None
    user = get_user_schema_from_entity(user_data, with_lexicons, with_sensitive_data)
    return user


async def get_user_from_username_or_email(
    username_or_email: str,
    session: AsyncSession,
    with_sensitive_data: bool = False,
    return_entity: bool = False,
) -> UserSchema | UserInDBSchema | User | None:
    statement = select(User).where(
        or_(User.username == username_or_email, User.email == username_or_email),
    )
    user_data = (await session.scalars(statement)).first()
    if not user_data:
        return None

    if return_entity:
        return user_data

    user = get_user_schema_from_entity(user_data, with_sensitive=with_sensitive_data)
    return user


async def add_user_to_lexicon(user_id: str, lexicon_id: str, session: AsyncSession):
    if get_user_from_id(user_id, session) is None:
        raise UserNotFoundException(f"User {user_id} not found.")
    if lexicon_service.get_lexicon_by_id(lexicon_id, session) is None:
        raise LexiconNotFoundException(f"Lexicon {user_id} not found.")
    user_to_lexicon_statement = select(UserToLexicon).where(
        UserToLexicon.lexicon_id == lexicon_id, UserToLexicon.user_id == user_id
    )
    if (await session.scalars(user_to_lexicon_statement)).first():
        raise UnauthorizedLexiconOperationException(
            f"User {user_id} is already in lexicon {lexicon_id}."
        )
    new_entity = UserToLexicon(
        user_id=user_id,
        lexicon_id=lexicon_id,
        is_admin=False,
        is_approved=False,
    )
    session.add(new_entity)


async def create_new_user(
    new_user: NewUserSchema,
    session: AsyncSession,
):
    if await get_user_from_username_or_email(new_user.email, session):
        raise EmailAdressAlreadyInUseException("The email address is already used.")
    if await get_user_from_username_or_email(new_user.username, session):
        raise UserAlreadyExistsException("The username is already taken.")
    new_entity = User(
        id=str(uuid4()),
        username=new_user.username,
        email=new_user.email,
        firstname=new_user.firstname,
        lastname=new_user.lastname,
        hashed_password=get_hash(new_user.password),
        email_verified=False,
    )
    session.add(new_entity)
    user = get_user_schema_from_entity(new_entity)
    await session.commit()
    return user


async def update_user_info(
    user_id: str,
    updated_info: UpdateUserSchema,
    session: AsyncSession,
):
    statement = select(User).where(User.id == user_id)
    user_data = (await session.scalars(statement)).first()
    if not user_data:
        raise UserNotFoundException("The user being modified does not exists.")
    user_data.firstname = updated_info.firstname
    user_data.lastname = updated_info.lastname
    updated_user = get_user_schema_from_entity(user_data)
    await session.commit()
    return updated_user


async def update_user_password(
    user_id: str,
    password_schema: UpdatePasswordSchema,
    session: AsyncSession,
):
    statement = select(User).where(User.id == user_id)
    user_data = (await session.scalars(statement)).first()
    if not user_data:
        raise UserNotFoundException("The user being modified does not exists.")
    if not verify_hash(password_schema.old_password, user_data.hashed_password):
        raise OldPasswordDoesNotMatch("The old password is incorrect.")
    user_data.hashed_password = get_hash(password_schema.new_password)
    updated_user = get_user_schema_from_entity(user_data)
    await session.commit()
    return updated_user


async def validate_user_account(mail: str, session: AsyncSession):
    """
    Set the account verification status to True.
    Args:
        validation_token: The token used to validate the account.

    Returns:
        None

    Raises:
        JWTError: If the token is invalid.
        UserNotFoundException: If the user does not exist.
    """
    statement = select(User).where(User.email == mail)
    user_data = (await session.scalars(statement)).first()
    if not user_data:
        raise UserNotFoundException("The user being modified does not exists.")
    user_data.email_verified = True
    await session.commit()

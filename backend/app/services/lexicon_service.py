from sqlalchemy import select, func, distinct, or_, and_, case, sql, delete
from sqlalchemy.orm import joinedload, aliased
from sqlalchemy.exc import IntegrityError
from base64 import b64encode
from uuid import uuid4

from app.database import AsyncSession
from app.exceptions import (
    LexiconNotFoundException,
    UnauthorizedLexiconOperationException,
)
from app.models import Lexicon, UserToLexicon, EntryToLexicon
from app.schemas import (
    UserSchema,
    LexiconSchema,
    LexiconMembershipSchema,
    NewLexiconSchema,
    SimpleLexiconMembershipSchema,
)
from app.services import user_service


def get_lexicon_statement(user: UserSchema | None):
    AllMembers = aliased(UserToLexicon, name="lexicon_members")
    statement = (
        select(
            Lexicon,
            UserToLexicon,
            func.count(
                distinct(
                    case(
                        (AllMembers.is_approved == True, AllMembers.user_id),
                        else_=sql.null(),
                    )
                )
            ).label("total_members"),
            func.count(
                distinct(
                    case(
                        (AllMembers.is_approved == False, AllMembers.user_id),
                        else_=sql.null(),
                    )
                )
            ).label("total_pending_members"),
            func.count(
                distinct(
                    case(
                        (EntryToLexicon.approved == True, EntryToLexicon.entry_id),
                        else_=sql.null(),
                    )
                )
            ).label("total_entries"),
            func.count(
                distinct(
                    case(
                        (
                            and_(
                                EntryToLexicon.approved == False,
                                EntryToLexicon.rejected_by_admin == False,
                            ),
                            EntryToLexicon.entry_id,
                        ),
                        else_=sql.null(),
                    )
                )
            ).label("total_pending_entries"),
        )
        .select_from(Lexicon)
        .outerjoin(
            UserToLexicon,
            and_(
                UserToLexicon.lexicon_id == Lexicon.id,
                (UserToLexicon.user_id == user.id) if user is not None else sql.false(),
                UserToLexicon.is_approved == True,
            ),
        )
        # Join for counting *all* members
        .outerjoin(AllMembers, AllMembers.lexicon_id == Lexicon.id)
        # Join for counting entries
        .outerjoin(Lexicon.lexicon_entries)
        .where(
            or_(
                Lexicon.is_public,
                UserToLexicon.user_id != sql.null(),
            )
        )
        .order_by(Lexicon.is_public.desc(), Lexicon.name)
        .group_by(Lexicon, UserToLexicon)
    )
    return statement


def _get_lexicon_membership_schema_from_row(row) -> LexiconMembershipSchema:
    (
        lexicon_data,
        membership_data,
        nb_members,
        nb_pending_members,
        nb_entries,
        nb_pending_entries,
    ) = row
    return LexiconMembershipSchema(
        is_admin=membership_data.is_admin if membership_data is not None else False,
        is_approved=(
            membership_data.is_approved if membership_data is not None else True
        ),
        lexicon=LexiconSchema.model_validate(lexicon_data),
        nb_members=nb_members,
        nb_pending_members=nb_pending_members,
        nb_entries=nb_entries,
        nb_pending_entries=nb_pending_entries,
    )


async def get_lexicon_by_id(
    lexicon_id: str, session: AsyncSession, user: UserSchema | None = None
) -> LexiconMembershipSchema:
    statement = get_lexicon_statement(user)
    statement = statement.where(Lexicon.id == lexicon_id)
    row = (await session.execute(statement)).first()
    if row is None:
        raise LexiconNotFoundException(f"Could not find lexicon with id {lexicon_id}.")
    return _get_lexicon_membership_schema_from_row(row)


async def get_lexicon_by_validation_code(
    invitation_code: str, session: AsyncSession
) -> Lexicon:
    statement = select(Lexicon).where(Lexicon.invitation_code == invitation_code)
    lexicon = (await session.execute(statement)).first()
    if lexicon is None:
        raise LexiconNotFoundException(
            f"Could not find lexicon with invitation code {invitation_code}."
        )
    return lexicon[0]


async def get_all_lexicons(
    session: AsyncSession, user: UserSchema | None = None
) -> list[LexiconMembershipSchema]:
    """
    Get all the lexicons visible by the user.
    If the user is not logged-in, then only public lexicons are returned.
    Otherwise, both public and private lexicons are returned.
    """
    statement = get_lexicon_statement(user)
    rows = (await session.execute(statement)).all()
    return [_get_lexicon_membership_schema_from_row(row) for row in rows]


async def get_lexicon_members(
    lexicon_id: str, session: AsyncSession, user: UserSchema
) -> list[SimpleLexiconMembershipSchema]:
    lexicon_membership = await get_lexicon_by_id(lexicon_id, session, user)
    if lexicon_membership.lexicon.is_public and not lexicon_membership.is_admin:
        raise UnauthorizedLexiconOperationException(
            "Cannot access members of a public lexicon if you're not administrator."
        )

    statement = (
        select(UserToLexicon)
        .where(
            UserToLexicon.lexicon_id == lexicon_membership.lexicon.id,
        )
        .options(joinedload(UserToLexicon.user))
    )
    if not lexicon_membership.is_admin:
        statement = statement.where(UserToLexicon.is_approved == True)
    memberships_data = (await session.scalars(statement)).unique()
    # TODO: remove sensitive data (email, has account been approved, ...)
    return [
        SimpleLexiconMembershipSchema(
            is_admin=data.is_admin,
            is_approved=data.is_approved,
            member=user_service.get_user_schema_from_entity(data.user),
        )
        for data in memberships_data
    ]


async def is_user_lexicon_admin(
    session: AsyncSession, user: UserSchema, lexicon_id: str
) -> bool:
    lexicon = await get_lexicon_by_id(lexicon_id, session, user)
    if not lexicon:
        return False

    query = select(UserToLexicon).where(
        UserToLexicon.lexicon_id == lexicon.id,
        UserToLexicon.user_id == user.id,
        UserToLexicon.is_admin == True,
    )

    result = await session.execute(query)
    admin_membership = result.scalar_one_or_none()

    return admin_membership is not None


async def generate_invitation_code(session: AsyncSession, max_length: int = 10):
    code = b64encode(str(uuid4()).encode("ascii"))[:max_length].decode("ascii")
    # Check if the code already exists in the database
    group_with_same_code = (
        await session.execute(select(Lexicon).where(Lexicon.invitation_code == code))
    ).scalar_one_or_none()

    if group_with_same_code is not None:
        # Regenerate code due to conflict with an existing invitation code. Rare but not impossible.
        return generate_invitation_code(session, max_length)
    return code


async def create_lexicon(
    session: AsyncSession,
    user: UserSchema,
    new_lexicon: NewLexiconSchema,
    public: bool = False,
) -> LexiconMembershipSchema:
    """
    Create a new lexicon.
    The user creating it is automatically added as an admin of the lexicon.
    """
    lexicon_id = str(uuid4())
    try:
        # Generate a unique invitation code

        lexicon = Lexicon(
            id=lexicon_id,
            name=new_lexicon.name,
            description=new_lexicon.description,
            is_public=public,
            source_url=new_lexicon.source_url,
            invitation_code=await generate_invitation_code(session),
        )
        session.add(lexicon)

    except Exception as e:
        await session.rollback()
        raise ValueError(f"Could not create lexicon: {e}")

    try:
        user_to_lexicon = UserToLexicon(
            user_id=user.id,
            lexicon_id=lexicon.id,
            is_admin=True,
            is_approved=True,
        )
        session.add(user_to_lexicon)

    except Exception as e:
        await session.rollback()
        raise ValueError(f"Could not add user to lexicon: {e}")

    await session.commit()
    return await get_lexicon_by_id(lexicon_id, session, user)


async def update_lexicon_info(
    lexicon_id: str,
    lexicon_info: NewLexiconSchema,
    session: AsyncSession,
    user: UserSchema,
) -> None:
    """
    Update the information of a lexicon.
    """
    statement = select(Lexicon, UserToLexicon).where(
        Lexicon.id == lexicon_id,
        UserToLexicon.user_id == user.id,
        UserToLexicon.is_admin == True,
    )
    lexicon, _ = (await session.execute(statement)).first()

    if lexicon is None:
        raise UnauthorizedLexiconOperationException(f"You cannot update this lexicon.")
    print(lexicon)
    lexicon.name = lexicon_info.name
    print(lexicon_info.description)
    lexicon.description = lexicon_info.description
    lexicon.source_url = lexicon_info.source_url
    await session.commit()


async def join_lexicon(
    session: AsyncSession,
    user: UserSchema,
    invitation_code: str,
) -> None:
    """
    Join a lexicon using an invitation code.
    The user is automatically added as a member of the lexicon.

    raises:
    LexiconNotFoundException : if the lexicon with the given invitation code does not exist.
    """
    lexicon = await get_lexicon_by_validation_code(invitation_code, session)
    try:
        user_to_lexicon = UserToLexicon(
            user_id=user.id,
            lexicon_id=lexicon.id,
            is_admin=False,
            is_approved=False,
        )
        session.add(user_to_lexicon)
        await session.commit()
    except IntegrityError:
        await session.rollback()
        raise ValueError(f"The user is already a (pending ?) member of the lexicon.")


async def remove_lexicon_member(
    session: AsyncSession, user: UserSchema, lexicon_id: str, accepted_user_id: str
) -> None:
    """
    Remove a lexicon member.
    """
    lexicon = await get_lexicon_by_id(lexicon_id, session, user)
    if not lexicon.is_admin:
        raise UnauthorizedLexiconOperationException(
            "A non-administrator user cannot accept members."
        )
    statement = delete(UserToLexicon).where(
        UserToLexicon.user_id == accepted_user_id,
        UserToLexicon.lexicon_id == lexicon.lexicon.id,
    )
    await session.execute(statement)
    await session.commit()


async def change_member_status(
    session: AsyncSession,
    current_user: UserSchema,
    lexicon_id: str,
    member_id: str,
    is_approved,
    is_admin,
) -> None:
    if not is_approved and is_admin:
        raise ValueError(
            "A user that is not approved cannot be promoted to administrator."
        )
    lexicon = await get_lexicon_by_id(lexicon_id, session, current_user)
    if not lexicon.is_admin:
        raise UnauthorizedLexiconOperationException(
            "User must be administrator to validate a lexicon member."
        )
    statement = select(UserToLexicon).where(
        UserToLexicon.user_id == member_id,
        UserToLexicon.lexicon_id == lexicon.lexicon.id,
    )
    lexicon_membership = (await session.scalars(statement)).first()
    if lexicon_membership is None:
        raise LexiconNotFoundException(
            f"Could not find user {member_id} in lexicon {lexicon_id}."
        )
    lexicon_membership.is_approved = is_approved
    lexicon_membership.is_admin = is_admin
    await session.commit()


async def refresh_invitation_code(
    lexicon_id: str, session: AsyncSession, user: UserSchema
) -> str:
    """
    Refresh the invitation code of a lexicon.
    """
    statement = select(Lexicon, UserToLexicon).where(
        Lexicon.id == lexicon_id,
        UserToLexicon.user_id == user.id,
        UserToLexicon.is_admin == True,
    )
    lexicon, _ = (await session.execute(statement)).first()

    if lexicon is None:
        raise UnauthorizedLexiconOperationException(f"You cannot update this lexicon.")

    new_code = await generate_invitation_code(session)
    lexicon.invitation_code = new_code
    await session.commit()
    return new_code


async def make_lexicon_private(
    lexicon_id: str, session: AsyncSession, user: UserSchema
) -> None:
    """
    Refresh the invitation code of a lexicon.
    """
    statement = select(Lexicon, UserToLexicon).where(
        Lexicon.id == lexicon_id,
        UserToLexicon.user_id == user.id,
        UserToLexicon.is_admin == True,
    )
    lexicon, _ = (await session.execute(statement)).first()

    if lexicon is None:
        raise UnauthorizedLexiconOperationException(f"You cannot update this lexicon.")

    lexicon.is_public = False
    await session.commit()


async def delete_lexicon(
    lexicon_id: str, session: AsyncSession, user: UserSchema
) -> None:

    lexicon = await get_lexicon_by_id(lexicon_id, session, user)

    if not lexicon.is_admin:
        raise UnauthorizedLexiconOperationException(
            "User must be administrator to delete a lexicon."
        )

    statement = delete(Lexicon).where(Lexicon.id == lexicon.lexicon.id)
    await session.execute(statement)
    await session.commit()

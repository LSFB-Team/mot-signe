import json
from typing import Annotated

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    status,
    Query,
    File,
    UploadFile,
    Form,
    Body,
)
from pydantic import ValidationError

import app.services.lexicon_entry_service as lexicon_entry_service
import app.services.lexicon_search_service as lexicon_search_service
import app.services.lexicon_service as lexicon_service
from app.database import AsyncSession, get_session
from app.exceptions import (
    LexiconNotFoundException,
    UnauthorizedLexiconOperationException,
)
from app.schemas import (
    UserSchema,
    NewLexiconEntrySchema,
    LexiconEntrySchema,
    LexiconMembershipSchema,
    NewLexiconSchema,
    SimpleLexiconMembershipSchema,
)
from app.services.authentication_service import (
    get_current_user,
    get_current_user_or_none,
)

router = APIRouter(prefix="/lexicons", tags=["Lexicons"])


@router.get("/me", response_model=list[LexiconMembershipSchema])
async def get_all_lexicons(
    current_user: Annotated[UserSchema, Depends(get_current_user_or_none)],
    db_session: Annotated[AsyncSession, Depends(get_session)],
):
    """
    Get all the lexicons relevant to the current user. This includes all
    the public lexicons and the lexicons the user is a member or admin of.
    """
    return await lexicon_service.get_all_lexicons(db_session, current_user)


@router.get("/search")
async def search_lexicon_entries(
    current_user: Annotated[UserSchema, Depends(get_current_user_or_none)],
    session: Annotated[AsyncSession, Depends(get_session)],
    page_nb: int = Query(alias="page", default=1, gt=0),
    limit: int = Query(default=8, gt=0, le=20),
    search: str = Query(default="", max_length=128),
    lexicon_ids: list[str] = Query(default_factory=lambda: []),
    sorting: str = Query(default="relevance"),
    own_only: bool = Query(default=False),
    sign_status: str = Query(default="all"),
) -> dict:
    if len(lexicon_ids) < 1:
        lexicon_ids = None
    if len(search) < 1:
        search = None
    entries, n_pages = await lexicon_search_service.search_lexicon_entries(
        page_nb=page_nb,
        limit=limit,
        search=search,
        lexicon_ids=lexicon_ids,
        sort_criterion=sorting,
        own_only=own_only,
        sign_status=sign_status,
        current_user=current_user,
        session=session,
    )
    return {"entries": entries, "n_pages": n_pages}


@router.post("/upload")
async def upload_sign_to_lexicon(
    metadata_str: Annotated[str, Form(alias="metadata")],
    video_file: Annotated[UploadFile, File()],
    current_user: Annotated[UserSchema, Depends(get_current_user)],
    db_session: Annotated[AsyncSession, Depends(get_session)],
) -> LexiconEntrySchema:
    try:
        new_entry_data = NewLexiconEntrySchema.model_validate_json(metadata_str)
    except ValidationError as err:
        raise HTTPException(status_code=422, detail=err.errors())
    except json.JSONDecodeError:
        raise HTTPException(
            status_code=400, detail="Invalid JSON format in metadata field."
        )
    try:
        return await lexicon_entry_service.upload_new_entry(
            video_file,
            new_entry_data,
            current_user,
            db_session,
        )
    except LexiconNotFoundException as err:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=err.message)


@router.post("/{sign_id}/hide/{group_id}")
async def hide_sign_route(
    current_user: Annotated[UserSchema, Depends(get_current_user)],
    sign_id: str,
    group_id: str,
):
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail="Not implemented yet.")


@router.post("/{sign_id}/show/{group_id}")
async def show_sign_route(
    current_user: Annotated[UserSchema, Depends(get_current_user)],
    sign_id: str,
    group_id: str,
):
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail="Not implemented yet.")


@router.get("/is_admin/{lexicon_id}")
async def is_user_lexicon_admin(
    db_session: Annotated[AsyncSession, Depends(get_session)],
    current_user: Annotated[UserSchema, Depends(get_current_user)],
    lexicon_id: str,
):
    is_admin = await lexicon_service.is_user_lexicon_admin(
        db_session, current_user, lexicon_id
    )
    return {"is_admin": is_admin}


@router.get("/{lexicon_id}", response_model=LexiconMembershipSchema)
async def get_lexicon_route(
    lexicon_id: str,
    current_user: Annotated[UserSchema, Depends(get_current_user_or_none)],
    db_session: Annotated[AsyncSession, Depends(get_session)],
):
    try:
        return await lexicon_service.get_lexicon_by_id(
            lexicon_id, db_session, current_user
        )
    except LexiconNotFoundException as err:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=err.message)


@router.patch("/{lexicon_id}")
async def update_lexicon_information_route(
    lexicon_id: str,
    lexicon_info: NewLexiconSchema,
    current_user: Annotated[UserSchema, Depends(get_current_user)],
    db_session: Annotated[AsyncSession, Depends(get_session)],
):
    try:
        await lexicon_service.update_lexicon_info(
            lexicon_id, lexicon_info, db_session, current_user
        )

        return {"message": "Lexicon updated"}
    except UnauthorizedLexiconOperationException as err:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=err.message)


@router.get("/{lexicon_id}/members", response_model=list[SimpleLexiconMembershipSchema])
async def get_lexicon_members(
    lexicon_id: str,
    current_user: Annotated[UserSchema, Depends(get_current_user)],
    db_session: Annotated[AsyncSession, Depends(get_session)],
) -> list[SimpleLexiconMembershipSchema]:
    try:
        members = await lexicon_service.get_lexicon_members(
            lexicon_id,
            db_session,
            current_user,
        )
    except LexiconNotFoundException as err:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=err.message)
    except UnauthorizedLexiconOperationException as err:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=err.message)
    return members


@router.post("/create")
async def create_lexicon(
    db_session: Annotated[AsyncSession, Depends(get_session)],
    current_user: Annotated[UserSchema, Depends(get_current_user)],
    lexicon: NewLexiconSchema,
):

    return await lexicon_service.create_lexicon(db_session, current_user, lexicon)


@router.post("/join")
async def join_lexicon(
    db_session: Annotated[AsyncSession, Depends(get_session)],
    current_user: Annotated[UserSchema, Depends(get_current_user)],
    invitation_code: str = Body(embed=True),
) -> bool:
    """
    Join a lexicon using an invitation code.

    Args:
        db_session (AsyncSession): The database session.
        current_user (UserSchema): The current user.
        invitation_code (str): The invitation code.
    raises:
        404: If the invitation code is invalid or the lexicon does not exist.
        400: If the user is already a member of the lexicon.
    """
    try:
        await lexicon_service.join_lexicon(db_session, current_user, invitation_code)
        return True
    except LexiconNotFoundException as err:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=err.message
        ) from err
    except ValueError as err:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid invitation code.",
        ) from err


@router.delete("/{lexicon_id}/members/{member_id}")
async def remove_member_from_lexicon(
    lexicon_id: str,
    member_id: str,
    db_session: Annotated[AsyncSession, Depends(get_session)],
    current_user: Annotated[UserSchema, Depends(get_current_user)],
):
    try:
        await lexicon_service.remove_lexicon_member(
            db_session, current_user, lexicon_id, member_id
        )
        return {"message": "User removed"}
    except LexiconNotFoundException as err:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=err.message)
    except UnauthorizedLexiconOperationException as err:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=err.message)


@router.patch("/{lexicon_id}/members/{member_id}/status")
async def change_member_status(
    lexicon_id: str,
    member_id: str,
    db_session: Annotated[AsyncSession, Depends(get_session)],
    current_user: Annotated[UserSchema, Depends(get_current_user)],
    is_approved: bool = Body(embed=True),
    is_admin: bool = Body(embed=True),
):
    """
    Update the membership status of a user in a lexicon.
    Raise:
    403 : If the connected user is not an admin of the lexicon.
    404 : If the lexicon or the join request to accept does not exist.
    """
    try:
        await lexicon_service.change_member_status(
            db_session, current_user, lexicon_id, member_id, is_approved, is_admin
        )
        return {"message": "The admin rights have been revoked"}
    except LexiconNotFoundException as err:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=err.message)
    except UnauthorizedLexiconOperationException as err:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=err.message)
    except ValueError as err:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(err))


@router.patch("/{lexicon_id}/refresh_code")
async def refresh_invitation_code_route(
    lexicon_id: str,
    db_session: Annotated[AsyncSession, Depends(get_session)],
    current_user: Annotated[UserSchema, Depends(get_current_user)],
):
    """
    Refresh the invitation code of a lexicon.
    Raise:
    403 : If the user is not authorized to refresh the code.
    """

    try:
        new_code = await lexicon_service.refresh_invitation_code(
            lexicon_id, db_session, current_user
        )
        return {"invitation_code": new_code}
    except UnauthorizedLexiconOperationException as err:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=err.message)


@router.patch("/{lexicon_id}/make_private")
async def make_lexicon_private_route(
    lexicon_id: str,
    db_session: Annotated[AsyncSession, Depends(get_session)],
    current_user: Annotated[UserSchema, Depends(get_current_user)],
):
    """
    Change the visibility of a lexicon to private.
    Raise:
    403 : If the user is not authorized to refresh the code.
    """

    try:
        await lexicon_service.make_lexicon_private(lexicon_id, db_session, current_user)
        return {"message": "lexicon made private"}
    except UnauthorizedLexiconOperationException as err:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=err.message)


@router.delete("/{lexicon_id}")
async def delete_lexicon_route(
    lexicon_id: str,
    db_session: Annotated[AsyncSession, Depends(get_session)],
    current_user: Annotated[UserSchema, Depends(get_current_user)],
):
    """
    Delete the lexicon with the given ID.
    Raise:
    403 : If the user is not authorized to delete the lexicon.
    """

    try:
        await lexicon_service.delete_lexicon(lexicon_id, db_session, current_user)
        return {"message": "lexicon deleted"}
    except UnauthorizedLexiconOperationException as err:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=err.message)

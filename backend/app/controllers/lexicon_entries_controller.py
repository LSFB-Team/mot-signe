from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Body, Query

from app.database import AsyncSession, get_session
from app.exceptions import (
    LexiconEntryNotFoundException,
    LexiconNotFoundException,
    UnauthorizedLexiconOperationException,
    WordNotFoundException,
)
from app.schemas import LexiconEntrySchema, UserSchema
from app.services.authentication_service import (
    get_current_user_or_none,
    get_current_user,
)
import app.services.lexicon_entry_service as lexicon_entry_service


router = APIRouter(prefix="/lexicon-entries", tags=["Lexicon Entries"])


@router.get("/{entry_id}/download/{extension}")
async def download_lexicon_entries(
    entry_id: str,
    extension: str,
    current_user: Annotated[UserSchema, Depends(get_current_user_or_none)],
    session: Annotated[AsyncSession, Depends(get_session)],
    verbose: bool = Query(default=False, description="Deprecated, ignored."),
):
    extension = extension.lower()
    if extension not in ["gif", "webp", "mp4", "webm"]:
        raise HTTPException(status_code=404)
    try:
        return await lexicon_entry_service.download_lexicon_entry(
            entry_id, extension, current_user, session
        )
    except LexiconEntryNotFoundException:
        raise HTTPException(status_code=404, detail="Lexicon entry not found.")


@router.get("/{entry_id}", response_model=LexiconEntrySchema)
async def get_entry_route(
    entry_id: str,
    current_user: Annotated[UserSchema, Depends(get_current_user_or_none)],
    session: Annotated[AsyncSession, Depends(get_session)],
) -> LexiconEntrySchema:
    try:
        return await lexicon_entry_service.get_lexical_entry_from_id(
            entry_id, current_user, session
        )
    except (LexiconEntryNotFoundException, UnauthorizedLexiconOperationException):
        raise HTTPException(status_code=404, detail="Lexicon entry not found.")


@router.post("/{entry_id}/words", response_model=LexiconEntrySchema)
async def add_word_to_sign_route(
    entry_id: str,
    current_user: Annotated[UserSchema, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_session)],
    new_word: str = Body(embed=True),
):
    """
    Associate a new word with a lexicon entry.

    Query Parameters:
        entry_id (str): The ID of the lexicon entry.
    Body Parameters:
        new_word (str): The new word to associate with the lexicon entry.
    """

    try:
        lexicon_entry = await lexicon_entry_service.add_word_to_sign_entry(
            entry_id, new_word, current_user, session
        )
        return lexicon_entry
    except LexiconEntryNotFoundException:
        raise HTTPException(status_code=404, detail="Lexicon entry not found.")
    except UnauthorizedLexiconOperationException:
        raise HTTPException(
            status_code=403, detail="You are not authorized to perform this operation."
        )


@router.delete("/{entry_id}/words/{word_id}", response_model=LexiconEntrySchema)
async def delete_word_from_sign_route(
    entry_id: str,
    word_id: str,
    current_user: Annotated[UserSchema, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_session)],
):
    """
    Delete a word from a lexicon entry.

    Query Parameters:
        entry_id (str): The ID of the lexicon entry.
        word_id (str): The ID of the word to delete.

    """
    try:
        lexicon_entry = await lexicon_entry_service.remove_word_from_entry(
            entry_id, word_id, current_user, session
        )
        return lexicon_entry
    except (LexiconEntryNotFoundException, WordNotFoundException):
        raise HTTPException(status_code=404, detail="Lexicon or word entry not found.")
    except UnauthorizedLexiconOperationException:
        raise HTTPException(
            status_code=403, detail="You are not authorized to perform this operation."
        )


@router.patch("/{entry_id}/words/{word_id}", response_model=LexiconEntrySchema)
async def update_word_from_sign_route(
    entry_id: str,
    word_id: str,
    current_user: Annotated[UserSchema, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_session)],
    new_word: str = Body(embed=True),
):
    """
    Replace a word of a lexicon entry by another one.

    Route Parameters:
        entry_id (str): The ID of the lexicon entry.
        word_id (str): The ID of the word to replace.
    Body Parameters:
        new_word (str): The new word.
    """
    try:
        await lexicon_entry_service.remove_word_from_entry(
            entry_id, word_id, current_user, session, commit=False
        )
        lexicon_entry = await lexicon_entry_service.add_word_to_sign_entry(
            entry_id, new_word, current_user, session
        )
        return lexicon_entry
    except (LexiconEntryNotFoundException, WordNotFoundException):
        raise HTTPException(status_code=404, detail="Lexicon or word entry not found.")
    except UnauthorizedLexiconOperationException:
        raise HTTPException(
            status_code=403, detail="You are not authorized to perform this operation."
        )


# Legacy duplicate of the route above, kept for compatibility (unused by the clients).
@router.patch("/{entry_id}/lexicons/{word_id}", response_model=LexiconEntrySchema)
async def legacy_update_word_from_sign_route(
    entry_id: str,
    word_id: str,
    current_user: Annotated[UserSchema, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_session)],
    new_word: str = Body(embed=True),
):
    """
    Replace a word of a lexicon entry by another one.

    Route Parameters:
        entry_id (str): The ID of the lexicon entry.
        word_id (str): The ID of the word to replace.
    Body Parameters:
        new_word (str): The new word.
    """
    try:
        await lexicon_entry_service.remove_word_from_entry(
            entry_id, word_id, current_user, session, commit=False
        )
        lexicon_entry = await lexicon_entry_service.add_word_to_sign_entry(
            entry_id, new_word, current_user, session
        )
        return lexicon_entry
    except (LexiconEntryNotFoundException, WordNotFoundException):
        raise HTTPException(status_code=404, detail="Lexicon or word entry not found.")
    except UnauthorizedLexiconOperationException:
        raise HTTPException(
            status_code=403, detail="You are not authorized to perform this operation."
        )


@router.post("/{entry_id}/share/{lexicon_id}")
async def share_lexion_entry_route(
    lexicon_id: str,
    entry_id: str,
    current_user: Annotated[UserSchema, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_session)],
):
    try:
        await lexicon_entry_service.share_lexicon_entry(
            entry_id, lexicon_id, current_user, session
        )
        return {"message": "Lexicon entry shared successfully."}
    except LexiconEntryNotFoundException:
        raise HTTPException(status_code=404, detail="Lexicon entry not found.")
    except LexiconNotFoundException:
        raise HTTPException(status_code=404, detail="Lexicon not found.")
    except UnauthorizedLexiconOperationException:
        raise HTTPException(
            status_code=403, detail="You are not authorized to perform this operation."
        )


@router.delete("/{entry_id}/unshare/{lexicon_id}")
async def unshare_lexicon_entry_route(
    lexicon_id: str,
    entry_id: str,
    current_user: Annotated[UserSchema, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_session)],
):
    try:
        await lexicon_entry_service.unshare_lexicon_entry(
            entry_id, lexicon_id, current_user, session
        )
        return {"message": "The entry is no longer shared in that lexicon."}
    except LexiconEntryNotFoundException:
        raise HTTPException(status_code=404, detail="Lexicon entry not found.")
    except LexiconNotFoundException:
        raise HTTPException(status_code=404, detail="Lexicon not found.")
    except UnauthorizedLexiconOperationException:
        raise HTTPException(
            status_code=403, detail="You are not authorized to perform this operation."
        )


@router.patch("/{entry_id}/lexicons/{lexicon_id}/accept")
async def accept_sign_recording_form(
    lexicon_id: str,
    entry_id: str,
    current_user: Annotated[UserSchema, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_session)],
):
    try:
        await lexicon_entry_service.update_entry_to_lexicon_status(
            entry_id, lexicon_id, True, current_user, session
        )
        return {"message": "Lexicon entry accepted successfully."}
    except LexiconEntryNotFoundException:
        raise HTTPException(status_code=404, detail="Lexicon entry not found.")
    except LexiconNotFoundException:
        raise HTTPException(status_code=404, detail="Lexicon not found.")
    except UnauthorizedLexiconOperationException:
        raise HTTPException(
            status_code=403, detail="You are not authorized to perform this operation."
        )


@router.patch("/{entry_id}/lexicons/{lexicon_id}/reject")
async def reject_sign_recording_form(
    lexicon_id: str,
    entry_id: str,
    current_user: Annotated[UserSchema, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_session)],
):

    try:
        await lexicon_entry_service.update_entry_to_lexicon_status(
            entry_id, lexicon_id, False, current_user, session
        )
        return {"message": "Lexicon entry rejected successfully."}
    except LexiconEntryNotFoundException:
        raise HTTPException(status_code=404, detail="Lexicon entry not found.")
    except LexiconNotFoundException:
        raise HTTPException(status_code=404, detail="Lexicon not found.")
    except UnauthorizedLexiconOperationException:
        raise HTTPException(
            status_code=403, detail="You are not authorized to perform this operation."
        )


@router.delete("/{entry_id}")
async def delete_lexicon_entry_route(
    entry_id: str,
    current_user: Annotated[UserSchema, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_session)],
):
    try:
        await lexicon_entry_service.delete_lexicon_entry(
            entry_id, current_user, session
        )
        return {"message": "Lexicon entry deleted successfully."}
    except LexiconEntryNotFoundException:
        raise HTTPException(status_code=404, detail="Lexicon entry not found.")
    except UnauthorizedLexiconOperationException as e:
        raise HTTPException(
            status_code=403,
            detail=e.message or "You are not authorized to perform this operation.",
        )

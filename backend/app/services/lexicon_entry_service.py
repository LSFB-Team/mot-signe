from datetime import datetime
from pathlib import Path
from typing import Optional
from uuid import uuid4

import aiofiles
from fastapi import UploadFile, HTTPException, status
from sqlalchemy import select, exists, and_, or_, delete
from sqlalchemy.orm import joinedload, selectinload

import app.services.download_service as download_service
import app.services.lexicon_service as lexicon_service
import app.services.user_service as user_service
import app.services.word_service as word_service
from app.database import AsyncSession
from app.exceptions import (
    LexiconEntryNotFoundException,
    UnauthorizedLexiconOperationException,
    WordNotFoundException,
)
from app.models import LexiconEntry, EntryToLexicon, Lexicon, UserToLexicon
from app.schemas import (
    NewLexiconEntrySchema,
    UserSchema,
    LexiconEntrySchema,
    WordSchema,
    EntryToLexiconSchema,
    LexiconSchema,
)


async def can_access_entry(
    entry_id: str, current_user: Optional[UserSchema], session: AsyncSession
):
    is_in_public_lexicon = (
        exists()
        .where(
            and_(
                EntryToLexicon.entry_id == LexiconEntry.id,
                Lexicon.id == EntryToLexicon.lexicon_id,
                Lexicon.is_public == True,
            )
        )
        .correlate(LexiconEntry)
    )
    if current_user is not None:
        is_in_shared_lexicon = (
            exists()
            .where(
                and_(
                    UserToLexicon.user_id == current_user.id,
                    UserToLexicon.is_approved == True,
                    EntryToLexicon.entry_id == LexiconEntry.id,
                    UserToLexicon.lexicon_id == EntryToLexicon.lexicon_id,
                    or_(
                        EntryToLexicon.approved == True,
                        UserToLexicon.is_admin == True,
                    ),
                )
            )
            .correlate(LexiconEntry)
        )
        access_statement = select(
            exists().where(
                LexiconEntry.id == entry_id,
                or_(
                    LexiconEntry.author_id == current_user.id,
                    is_in_public_lexicon,
                    is_in_shared_lexicon,
                ),
            )
        )
    else:
        access_statement = select(
            exists().where(
                LexiconEntry.id == entry_id,
                is_in_public_lexicon,
            )
        )
    return await session.scalar(access_statement)


def can_user_edit_entry(current_user: UserSchema, entry_schema: LexiconEntrySchema):
    admin_lexicon_ids = set(
        map(
            lambda lex_mem: lex_mem.lexicon.id,
            filter(lambda lex_mem: lex_mem.is_admin, current_user.lexicons),
        )
    )
    entry_lexicon_ids = set(
        map(lambda lex_mem: lex_mem.lexicon.id, entry_schema.lexicons)
    )
    is_user_admin_of_entry = len(admin_lexicon_ids.intersection(entry_lexicon_ids)) > 0
    is_user_author = (entry_schema.author is not None) and (
        entry_schema.author.id == current_user.id
    )
    return is_user_admin_of_entry or is_user_author


def can_user_approve_entry(current_user: UserSchema, entry_schema: LexiconEntrySchema):
    admin_lexicon_ids = set(
        map(
            lambda lex_mem: lex_mem.lexicon.id,
            filter(lambda lex_mem: lex_mem.is_admin, current_user.lexicons),
        )
    )
    entry_lexicon_ids = set(
        map(lambda lex_mem: lex_mem.lexicon.id, entry_schema.lexicons)
    )
    is_user_admin_of_entry = len(admin_lexicon_ids.intersection(entry_lexicon_ids)) > 0
    return is_user_admin_of_entry


async def get_lexical_entry_from_id(
    entry_id: str,
    current_user: Optional[UserSchema],
    session: AsyncSession,
    get_entity=False,
):
    can_access = await can_access_entry(entry_id, current_user, session)
    if not can_access:
        raise UnauthorizedLexiconOperationException(
            f"User cannot access lexicon entry with id {entry_id}."
        )
    statement = (
        select(LexiconEntry)
        .where(LexiconEntry.id == entry_id)
        .options(
            joinedload(LexiconEntry.author),
            joinedload(LexiconEntry.words),
            selectinload(LexiconEntry.lexicons).joinedload(EntryToLexicon.lexicon),
        )
    )
    entry_data = (await session.scalars(statement)).first()
    if not entry_data:
        raise LexiconEntryNotFoundException(
            f"Could not find lexical entry with id {entry_id}."
        )
    if get_entity:
        return entry_data
    return get_entry_schema_from_entity(entry_data, current_user=current_user)


def check_video_file(video_file: UploadFile):
    allowed_extensions = {"mp4", "webm", "gif", "webp", "mov", "avi"}
    allowed_mimetypes = {"video/mp4", "video/webm", "image/gif", "image/webp", "video/quicktime", "video/avi"}
    file_extension = video_file.filename.split(".")[-1].lower()
    mimetype = f"video/{file_extension}"
    if (video_file.content_type not in allowed_mimetypes) or (file_extension not in allowed_extensions):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid file format. Only this extensions are allowed: {', '.join(allowed_extensions)}",
        )
    if video_file.size > 5 * 1024 * 1024:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Cannot upload video files bigger than 5MB."
        )
    return file_extension, mimetype


async def save_video_file(video_file: UploadFile, filepath: str):
    try:
        async with aiofiles.open(filepath, "wb") as out_file:
            while content := await video_file.read(1024 * 1024):  # Read file in chunks
                await out_file.write(content)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to save file video file.",
        )


async def upload_new_entry(
    video_file: UploadFile,
    new_entry: NewLexiconEntrySchema,
    user: UserSchema,
    session: AsyncSession,
):
    file_extension, mimetype = check_video_file(video_file)
    entry_id = str(uuid4())
    video_path = f"uploads/{entry_id}.webm"

    # Raise an exception if the user cannot access one of the lexicons or if it does not exist
    lex_memberships = [
        await lexicon_service.get_lexicon_by_id(lexicon_id, session, user)
        for lexicon_id in new_entry.lexicon_ids
    ]
    existing_word_entities, new_word_entities = await word_service.get_or_create_words(
        new_entry.words, session, return_entities=True
    )
    entry_entity = LexiconEntry(
        id=entry_id,
        video_filename=video_path,
        gloss=None,
        mime_type=mimetype,
        created_at=datetime.now(),
        author_id=user.id,
    )
    for entity in existing_word_entities:
        entry_entity.words.append(entity)
    for entity in new_word_entities:
        entry_entity.words.append(entity)
    session.add(entry_entity)
    for lex_membership in lex_memberships:
        session.add(
            EntryToLexicon(
                entry_id=entry_id,
                lexicon_id=lex_membership.lexicon.id,
                approved=lex_membership.is_admin,
                rejected_by_admin=False,
            )
        )
    await session.flush()
    lexical_entry = await get_lexical_entry_from_id(entry_id, user, session)
    try:
        if file_extension == "webm":
            await save_video_file(video_file, f"static/videos/{video_path}")
        else:
            await download_service.convert_uploaded_video(video_file, f"static/videos/{video_path}")
    except HTTPException:
        await session.rollback()
        raise
    await session.commit()
    return lexical_entry


async def new_entry_for_existing_video(
        video_path: str,
        mime_type: str,
        new_entry: NewLexiconEntrySchema,
        session: AsyncSession,
        lexicon_id: str,
        author_id: str | None = None,
        ):
    entry_id = str(uuid4())
    existing_word_entities, new_word_entities = await word_service.get_or_create_words(
        new_entry.words, session, return_entities=True
    )
    entry_entity = LexiconEntry(
        id=entry_id,
        video_filename=video_path,
        gloss=None,
        mime_type=mime_type,
        created_at=datetime.now(),
        author_id=author_id,
    )
    for entity in existing_word_entities:
        entry_entity.words.append(entity)
    for entity in new_word_entities:
        entry_entity.words.append(entity)
    session.add(
        EntryToLexicon(
            entry_id=entry_id,
            lexicon_id=lexicon_id,
            approved=True,
            rejected_by_admin=False,
        )
    )
    session.add(entry_entity)
    await session.commit()



async def download_lexicon_entry(
    entry_id: str,
    target_extension: str,
    current_user: Optional[UserSchema],
    session: AsyncSession,
    verbose: bool = False,
):
    lexicon_entry: LexiconEntrySchema = await get_lexical_entry_from_id(
        entry_id, current_user, session
    )
    return await download_service.convert_video(
        video_file_path=Path(f"static/videos/{lexicon_entry.video_filename}"),
        video_mime_type=lexicon_entry.mime_type,
        target_extension=target_extension,
        target_output_path=f"static/videos/converted/{entry_id}.{target_extension}",
        verbose=verbose,
    )


def get_entry_schema_from_entity(
    entity,
    with_author=True,
    with_lexicons=True,
    current_user: Optional[UserSchema] = None,
    word_scores: dict[str, float] | None = None,
):
    if with_author:
        author = (
            user_service.get_user_schema_from_entity(entity.author)
            if entity.author is not None
            else None
        )
    else:
        author = None
    if with_lexicons:
        lexicons = [
            EntryToLexiconSchema(
                approved=entry_to_lexicon_data.approved,
                rejected_by_admin=entry_to_lexicon_data.rejected_by_admin,
                lexicon=LexiconSchema.model_validate(entry_to_lexicon_data.lexicon),
            )
            for entry_to_lexicon_data in entity.lexicons
        ]
    else:
        lexicons = []
    words = [WordSchema.model_validate(word_data) for word_data in entity.words]
    if word_scores is not None:
        for word in words:
            score = word_scores.get(word.normalized)
            score = score if score is not None else 0
            word.score = score
        words = list(sorted(words, key=lambda w: w.score, reverse=True))
    entry_schema = LexiconEntrySchema(
        id=entity.id,
        video_filename=entity.video_filename,
        mime_type=entity.mime_type,
        gloss=entity.gloss,
        created_at=entity.created_at,
        author=author,
        words=words,
        lexicons=lexicons,
    )
    if current_user is not None:
        editable = can_user_edit_entry(current_user, entry_schema)
        approvable = can_user_approve_entry(current_user, entry_schema)
    else:
        editable = False
        approvable = False
    entry_schema.editable = editable
    entry_schema.approvable = approvable
    return entry_schema


async def add_word_to_sign_entry(
    entry_id: str,
    new_word: str,
    current_user: UserSchema,
    session: AsyncSession,
    commit: bool = True,
) -> LexiconEntrySchema:
    """
    Associate a new word with a lexicon entry.

    Raises:
        UnauthorizedLexiconOperationException: If the user does not have permission to edit the entry.
        LexiconEntryNotFoundException: If the entry with the given ID does not exist.
        WordAlreadyAssociatedException: If the word is already associated with the entry.
    """
    lexicon_entry_entity = await get_lexical_entry_from_id(
        entry_id, current_user, session, get_entity=True
    )
    lexicon_entry_schema = get_entry_schema_from_entity(lexicon_entry_entity)

    if not can_user_edit_entry(current_user, lexicon_entry_schema):
        raise UnauthorizedLexiconOperationException(
            f"User has no permission to edit lexicon entry with id {entry_id}."
        )
    word = await word_service.get_or_create_word(new_word, session, return_entity=True)
    if word not in lexicon_entry_entity.words:
        lexicon_entry_entity.words.append(word)
    lexicon_entry_schema = get_entry_schema_from_entity(lexicon_entry_entity)
    if commit:
        await session.commit()
    return lexicon_entry_schema


async def remove_word_from_entry(
    entry_id: str,
    word_id: str,
    current_user: UserSchema,
    session: AsyncSession,
    commit: bool = True,
) -> LexiconEntrySchema:
    """
    Associate a new word with a lexicon entry.

    Raises:
        UnauthorizedLexiconOperationException: If the user does not have permission to edit the entry.
        LexiconEntryNotFoundException: If the entry with the given ID does not exist.
        WordAlreadyAssociatedException: If the word is already associated with the entry.
    """
    lexicon_entry_entity = await get_lexical_entry_from_id(
        entry_id, current_user, session, get_entity=True
    )
    lexicon_entry_schema = get_entry_schema_from_entity(lexicon_entry_entity)
    if not can_user_edit_entry(current_user, lexicon_entry_schema):
        raise UnauthorizedLexiconOperationException(
            f"User has no permission to edit lexicon entry with id {entry_id}."
        )
    word = await word_service.get_word_by_id(word_id, session, return_entities=True)
    if word is None:
        raise WordNotFoundException(f"Could not find word with id {word_id}.")

    for existing_word in lexicon_entry_entity.words:
        if existing_word.id == word.id:
            lexicon_entry_entity.words.remove(existing_word)
            break
        # await word_service.remove_orphaned_words(session, commit=False) TODO: necessary ?
    lexicon_entry_schema = get_entry_schema_from_entity(lexicon_entry_entity)
    if commit:
        await session.commit()
    return lexicon_entry_schema


async def share_lexicon_entry(
    entry_id: str,
    lexicon_id: str,
    current_user: UserSchema,
    session: AsyncSession,
) -> LexiconEntrySchema:
    """
    Share a lexicon entry with a lexicon.

    Raises:
        UnauthorizedLexiconOperationException: If the user does not have permission to edit the entry.
        LexiconEntryNotFoundException: If the entry with the given ID does not exist.
        LexiconNotFoundException: If the lexicon with the given ID does not exist.
    """
    lexicon_entry_entity = await get_lexical_entry_from_id(
        entry_id, current_user, session, get_entity=True
    )

    if lexicon_entry_entity.author_id != current_user.id:
        raise UnauthorizedLexiconOperationException(
            f"User has no permission to share lexicon entry with id {entry_id}."
        )

    lexicon_membership = await lexicon_service.get_lexicon_by_id(
        lexicon_id, session, current_user
    )

    if not lexicon_membership.is_approved:
        raise UnauthorizedLexiconOperationException(
            f"User has no permission to share an entry for lexicon {lexicon_id}."
        )

    approved = False
    if lexicon_membership.is_admin:
        approved = True

    sharing_object = EntryToLexicon(
        entry_id=entry_id,
        lexicon_id=lexicon_membership.lexicon.id,
        approved=approved,
        rejected_by_admin=False,
    )

    session.add(sharing_object)
    await session.commit()


async def unshare_lexicon_entry(
    entry_id: str,
    lexicon_id: str,
    current_user: UserSchema,
    session: AsyncSession,
) -> LexiconEntrySchema:

    # Check if the user can access the entry
    lexicon_entry_entity = await get_lexical_entry_from_id(
        entry_id, current_user, session, get_entity=True
    )

    if lexicon_entry_entity.author_id != current_user.id:
        raise UnauthorizedLexiconOperationException(
            f"User has no permission to share lexicon entry with id {entry_id}."
        )

    statement = delete(EntryToLexicon).where(
        and_(
            EntryToLexicon.entry_id == lexicon_entry_entity.id,
            EntryToLexicon.lexicon_id == lexicon_id,
        )
    )
    await session.execute(statement)
    await session.commit()


async def update_entry_to_lexicon_status(
    entry_id: str,
    lexicon_id: str,
    accept: bool,
    current_user: UserSchema,
    session: AsyncSession,
) -> LexiconEntrySchema:
    """
    Accept a lexicon entry in a lexicon.

    Raises:
        UnauthorizedLexiconOperationException: If the user does not have permission to edit the entry.
        LexiconEntryNotFoundException: If the entry with the given ID does not exist.
        LexiconNotFoundException: If the lexicon with the given ID does not exist.
    """
    lexicon_entry_entity = await get_lexical_entry_from_id(
        entry_id, current_user, session, get_entity=True
    )

    lexicon_membership = await lexicon_service.get_lexicon_by_id(
        lexicon_id, session, current_user
    )

    if not lexicon_membership.is_admin:
        raise UnauthorizedLexiconOperationException(
            f"User has no permission to accept an entry for lexicon {lexicon_id}."
        )

    statement = select(EntryToLexicon).where(
        and_(
            EntryToLexicon.entry_id == lexicon_entry_entity.id,
            EntryToLexicon.lexicon_id == lexicon_membership.lexicon.id,
        )
    )

    entry_to_lexicon = (await session.scalars(statement)).first()
    if entry_to_lexicon is None:
        raise LexiconEntryNotFoundException(
            f"Could not find entry {entry_id} in lexicon {lexicon_id}."
        )

    if accept:
        entry_to_lexicon.approved = True
        entry_to_lexicon.rejected_by_admin = False
    else:
        entry_to_lexicon.rejected_by_admin = True
        entry_to_lexicon.approved = False

    await session.commit()


async def delete_lexicon_entry(
    entry_id: str,
    current_user: UserSchema,
    session: AsyncSession,
) -> None:
    """
    Accept a lexicon entry in a lexicon.

    Raises:
        UnauthorizedLexiconOperationException: If the user does not have permission to edit the entry.
        LexiconEntryNotFoundException: If the entry with the given ID does not exist.
    """
    lexicon_entry_entity = await get_lexical_entry_from_id(
        entry_id, current_user, session, get_entity=True
    )

    if lexicon_entry_entity.author_id != current_user.id:
        raise UnauthorizedLexiconOperationException(
            f"User can only delete their own entries."
        )

    # Delete the entry from the database
    statement = delete(LexiconEntry).where(LexiconEntry.id == lexicon_entry_entity.id)
    await session.execute(statement)
    await session.commit()

import logging
from datetime import datetime
from typing import Optional
from uuid import uuid4

from fastapi import UploadFile, HTTPException, status
from fastapi.responses import FileResponse
from sqlalchemy import select, exists, and_, or_, delete
from sqlalchemy.orm import joinedload, selectinload

import app.media_client as media_client
import app.video_storage as video_storage
import app.services.lexicon_service as lexicon_service
import app.services.user_service as user_service
import app.services.word_service as word_service
from app.database import AsyncSession
from app.exceptions import (
    LexiconEntryNotFoundException,
    UnauthorizedLexiconOperationException,
    WordNotFoundException,
    InvalidVideoException,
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


logger = logging.getLogger(__name__)

MAX_UPLOAD_BYTES = 5 * 1024 * 1024
ALLOWED_UPLOAD_EXTENSIONS = {"mp4", "webm", "gif", "webp", "mov", "avi", "mkv"}
ALLOWED_UPLOAD_MIME_TYPES = {
    "video/mp4", "video/webm", "image/gif", "image/webp",
    "video/quicktime", "video/avi", "video/x-msvideo", "video/x-matroska",
}
# Every uploaded video is normalized to this format by the media service.
STORED_EXTENSION = "webm"
STORED_MIME_TYPE = "video/webm"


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


def _bare_mime_type(mime_type: str | None) -> str:
    """`video/webm;codecs=vp9` -> `video/webm`."""
    return (mime_type or "").split(";")[0].strip().lower()


def check_video_file(video_file: UploadFile) -> None:
    """
    Checks the extension, MIME type and size of an uploaded video.
    The actual content is checked by the media service when it converts the video.

    Raises:
        HTTPException(400): if the file is not accepted.
    """
    # Some clients build the filename from the full MIME type (`video.webm;codecs=vp9`).
    filename = (video_file.filename or "").split(";")[0]
    extension = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    if (
        _bare_mime_type(video_file.content_type) not in ALLOWED_UPLOAD_MIME_TYPES
        or extension not in ALLOWED_UPLOAD_EXTENSIONS
    ):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid file format. Only these extensions are allowed: {', '.join(sorted(ALLOWED_UPLOAD_EXTENSIONS))}",
        )
    if video_file.size is not None and video_file.size > MAX_UPLOAD_BYTES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Cannot upload video files bigger than 5MB."
        )


async def _read_upload(video_file: UploadFile) -> bytes:
    data = await video_file.read(MAX_UPLOAD_BYTES + 1)
    if len(data) > MAX_UPLOAD_BYTES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Cannot upload video files bigger than 5MB."
        )
    if not data:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Empty video file.")
    return data


async def upload_new_entry(
    video_file: UploadFile,
    new_entry: NewLexiconEntrySchema,
    user: UserSchema,
    session: AsyncSession,
):
    """
    Creates a new entry from an uploaded video. The video is normalized (WebM VP9,
    no audio) by the media service before being stored.

    Raises:
        HTTPException(400): invalid file.
        InvalidVideoException: the media service could not decode the video.
        MediaServiceUnavailableException: the media service is down.
        LexiconNotFoundException: one of the lexicons is not accessible.
    """
    check_video_file(video_file)
    raw_video = await _read_upload(video_file)

    # Raise an exception if the user cannot access one of the lexicons or if it does not exist
    lex_memberships = [
        await lexicon_service.get_lexicon_by_id(lexicon_id, session, user)
        for lexicon_id in new_entry.lexicon_ids
    ]

    # Convert before touching the database: a failure leaves nothing behind.
    try:
        video = await media_client.convert(
            raw_video, STORED_EXTENSION, video_file.filename or "video", _bare_mime_type(video_file.content_type)
        )
    except InvalidVideoException as err:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid video file.") from err

    entry_id = str(uuid4())
    video_filename = video_storage.upload_filename(entry_id)
    existing_word_entities, new_word_entities = await word_service.get_or_create_words(
        new_entry.words, session, return_entities=True
    )
    entry_entity = LexiconEntry(
        id=entry_id,
        video_filename=video_filename,
        gloss=None,
        mime_type=STORED_MIME_TYPE,
        created_at=datetime.now(),
        author_id=user.id,
    )
    entry_entity.words.extend(existing_word_entities)
    entry_entity.words.extend(new_word_entities)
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

    await video_storage.save_upload(video_filename, video)
    try:
        await session.commit()
    except BaseException:
        video_storage.delete_entry_files(entry_id, video_filename)
        raise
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
) -> FileResponse:
    """
    Returns the video of an entry in the requested format. Conversions are done
    by the media service and cached in `static/videos/converted/`.

    Raises:
        LexiconEntryNotFoundException: the entry doesn't exist, isn't accessible or its video is missing.
        MediaServiceUnavailableException: the media service is down.
    """
    try:
        lexicon_entry: LexiconEntrySchema = await get_lexical_entry_from_id(
            entry_id, current_user, session
        )
    except UnauthorizedLexiconOperationException as err:
        raise LexiconEntryNotFoundException(err.message) from err

    media_type = media_client.OUTPUT_MEDIA_TYPES[target_extension]
    download_name = f"{entry_id}.{target_extension}"
    source = video_storage.source_path(lexicon_entry.video_filename)

    if lexicon_entry.mime_type == media_type and source.suffix.lower() == f".{target_extension}":
        if not source.is_file():
            raise LexiconEntryNotFoundException(f"Video file of entry {entry_id} is missing.")
        return FileResponse(source, media_type=media_type, filename=download_name)

    cached = video_storage.converted_path(entry_id, target_extension)
    if not cached.is_file():
        try:
            data = await video_storage.read_source(lexicon_entry.video_filename)
        except FileNotFoundError as err:
            raise LexiconEntryNotFoundException(f"Video file of entry {entry_id} is missing.") from err
        try:
            converted = await media_client.convert(data, target_extension, source.name, lexicon_entry.mime_type)
        except InvalidVideoException as err:
            # The stored video itself is broken: nothing the client can do about it.
            logger.error("Stored video of entry %s cannot be converted: %s", entry_id, err.message)
            raise HTTPException(status_code=500, detail="The video of this entry cannot be converted.") from err
        await video_storage.write_atomic(cached, converted)
    return FileResponse(cached, media_type=media_type, filename=download_name)


def get_entry_schema_from_entity(
    entity,
    with_author=True,
    with_lexicons=True,
    current_user: Optional[UserSchema] = None,
    word_scores: dict[str, float] | None = None,
):
    if with_author and entity.author is not None:
        author = user_service.get_public_user_schema(entity.author)
    else:
        author = None
    if with_lexicons:
        admin_lexicon_ids = set()
        if current_user is not None and current_user.lexicons:
            admin_lexicon_ids = {
                membership.lexicon.id
                for membership in current_user.lexicons
                if membership.is_admin and membership.lexicon is not None
            }
        lexicons = [
            EntryToLexiconSchema(
                approved=entry_to_lexicon_data.approved,
                rejected_by_admin=entry_to_lexicon_data.rejected_by_admin,
                lexicon=LexiconSchema.from_entity(
                    entry_to_lexicon_data.lexicon,
                    with_invitation_code=entry_to_lexicon_data.lexicon_id in admin_lexicon_ids,
                ),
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
    lexicon_entry_schema = get_entry_schema_from_entity(lexicon_entry_entity, current_user=current_user)

    if not can_user_edit_entry(current_user, lexicon_entry_schema):
        raise UnauthorizedLexiconOperationException(
            f"User has no permission to edit lexicon entry with id {entry_id}."
        )
    word = await word_service.get_or_create_word(new_word, session, return_entity=True)
    if word not in lexicon_entry_entity.words:
        lexicon_entry_entity.words.append(word)
    lexicon_entry_schema = get_entry_schema_from_entity(lexicon_entry_entity, current_user=current_user)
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
    Remove a word from a lexicon entry.

    Raises:
        UnauthorizedLexiconOperationException: If the user does not have permission to edit the entry.
        LexiconEntryNotFoundException: If the entry with the given ID does not exist.
        WordNotFoundException: If the word does not exist.
    """
    lexicon_entry_entity = await get_lexical_entry_from_id(
        entry_id, current_user, session, get_entity=True
    )
    lexicon_entry_schema = get_entry_schema_from_entity(lexicon_entry_entity, current_user=current_user)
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
    lexicon_entry_schema = get_entry_schema_from_entity(lexicon_entry_entity, current_user=current_user)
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
    Delete a lexicon entry (author only), then its video files.

    Raises:
        UnauthorizedLexiconOperationException: If the user is not the author of the entry.
        LexiconEntryNotFoundException: If the entry with the given ID does not exist.
    """
    lexicon_entry_entity = await get_lexical_entry_from_id(
        entry_id, current_user, session, get_entity=True
    )

    if lexicon_entry_entity.author_id != current_user.id:
        raise UnauthorizedLexiconOperationException(
            "User can only delete their own entries."
        )

    entry_id, video_filename = lexicon_entry_entity.id, lexicon_entry_entity.video_filename
    statement = delete(LexiconEntry).where(LexiconEntry.id == entry_id)
    await session.execute(statement)
    await session.commit()
    video_storage.delete_entry_files(entry_id, video_filename)

from uuid import uuid4

from unidecode import unidecode
from sqlalchemy import select, insert, delete

from app.database import AsyncSession
from app.models import Word, LexiconEntry
from app.schemas import WordSchema


async def get_or_create_words(
    words: list[str], session: AsyncSession, return_entities=False
):
    """
    Based on the provided list of words, this function returns all the DB records
    that match the words in the list. If a word is not found, it is added to the DB.
    """
    words = [word.strip().lower() for word in words]

    existing_word_entities = (
        await session.scalars(select(Word).where(Word.word.in_(words)))
    ).all()
    existing_words = [entity.word for entity in existing_word_entities]
    remaining_words = set(words) - set(existing_words)
    if len(remaining_words) > 0:
        statement = (
            insert(Word)
            .values(
                [
                    dict(
                        id=str(uuid4()),
                        word=word,
                        normalized=unidecode(word),
                        definition=None,
                    )
                    for word in remaining_words
                ]
            )
            .returning(Word)
        )
        rows = (await session.execute(statement)).fetchall()
    else:
        rows = []
    new_word_entities = [data[0] for data in rows]
    if return_entities:
        return existing_word_entities, new_word_entities

    existing_word_schemas = [
        WordSchema.model_validate(data) for data in existing_word_entities
    ]
    new_word_schemas = [
        WordSchema.model_validate(entity) for entity in new_word_entities
    ]
    return existing_word_schemas, new_word_schemas


async def get_or_create_word(
    word: str, session: AsyncSession, return_entity=False
) -> WordSchema | Word:
    """
    Based on the provided word, this function returns its DB record or creates it if it doesn't exist.
    Careful, this function does not commit the transaction!
    """
    word = word.strip().lower()

    existing_word_entity = (
        await session.scalars(select(Word).where(Word.word == word))
    ).first()
    if existing_word_entity is None:
        inserted_word = dict(
            id=str(uuid4()),
            word=word,
            normalized=unidecode(word),
            definition=None,
        )
        statement = insert(Word).values(inserted_word).returning(Word)
        existing_word_entity = (await session.execute(statement)).first()[0]
    if return_entity:
        return existing_word_entity
    return WordSchema.model_validate(existing_word_entity)


async def get_word_by_id(
    word_id: str, session: AsyncSession, return_entities=False
) -> WordSchema | Word | None:
    """
    Based on the provided word ID, this function returns its DB record.
    """
    word_entity = (
        await session.scalars(select(Word).where(Word.id == word_id))
    ).first()
    if word_entity is None:
        return None
    if return_entities:
        return word_entity
    return WordSchema.model_validate(word_entity)


async def remove_orphaned_words(session: AsyncSession, commit=True) -> None:
    """
    Remove all the words in the DB that are not associated with any lexicon entry.
    """

    statement = select(Word).where(~Word.lexicon_entries.any())
    orphaned_words = (await session.scalars(statement)).all()
    print(f"Orphaned words: {len(orphaned_words)}")
    if orphaned_words:
        statement = delete(Word).where(
            Word.id.in_([word.id for word in orphaned_words])
        )
        await session.execute(statement)

        if commit:
            await session.commit()

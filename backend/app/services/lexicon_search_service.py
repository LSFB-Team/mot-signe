import asyncio
import logging

from sqlalchemy import or_, and_, select, func, Select, case, Float, asc, desc
from sqlalchemy.orm import joinedload, selectinload, aliased
from unidecode import unidecode

import app.services.lexicon_entry_service as lexicon_entry_service
from app.database import AsyncSession
from app.models import (
    LexiconEntry,
    Word,
    Lexicon,
    EntryToLexicon,
    User,
    UserToLexicon,
)
from app.schemas import (
    LexiconEntrySchema,
    UserSchema,
)
from app.search_engine import meilisearch_client


logger = logging.getLogger(__name__)


def _get_lexicon_search_statement(
    filter_words: list[str] | None = None,
    word_scores: dict[str, float] | None = None,
    filter_lexicon_ids: list[str] | None = None,
    current_user: UserSchema | None = None,
    sort_criterion: str = "relevance",
    own_only: bool = False,
    sign_status: str = "all",
) -> tuple[Select, Select]:
    entries_ids_statement = (
        select(LexiconEntry.id.label("id"))
        .select_from(LexiconEntry)
        .join(LexiconEntry.words)
        .join(LexiconEntry.lexicons, isouter=True)
        .join(EntryToLexicon.lexicon, isouter=True)
        .join(Lexicon.members, isouter=True)
    )
    # Filters by words if necessary
    if filter_words is not None:
        entries_ids_statement = entries_ids_statement.where(
            Word.normalized.in_(filter_words)
        )

    # compute the various research scores
    if filter_words and word_scores:
        score_case_statement = case(
            word_scores,
            value=Word.normalized,
            else_=0.0,
        )
        score_calculation = func.max(score_case_statement).label(
            "total_relevance_score"
        )
        entries_ids_statement = entries_ids_statement.add_columns(score_calculation)
    else:
        entries_ids_statement = entries_ids_statement.add_columns(
            func.cast(0.0, Float).label("total_relevance_score")
        )

    # For each word keep a count
    entries_ids_statement = entries_ids_statement.add_columns(
        func.count(Word.id).label("word_count")
    )

    # Filter by lexicon if necessary. Only signs with an EntryToLexicon pointing
    # to those lexicons are kept
    if filter_lexicon_ids is not None:
        entries_ids_statement = entries_ids_statement.where(
            Lexicon.id.in_(filter_lexicon_ids)
        )

    # If not logged-in, only approved entries from public lexicons
    if current_user is None:
        entries_ids_statement = entries_ids_statement.where(
            and_(
                EntryToLexicon.approved == True,
                Lexicon.is_public == True,
            )
        )
    # If logged-in...
    # If own only, then filter by author id
    elif own_only:
        entries_ids_statement = entries_ids_statement.where(
            or_(LexiconEntry.author_id == current_user.id)
        )
    # If logged-in and not own only, satisfy ONE of those conditions:
    # - user is author
    # - entry in lexicon where user is a member AND (approved entry OR admin)
    # - entry in public lexicon AND approved entry
    else:
        entries_ids_statement = entries_ids_statement.where(
            or_(
                LexiconEntry.author_id == current_user.id,
                and_(
                    UserToLexicon.user_id == current_user.id,
                    or_(
                        EntryToLexicon.approved == True,
                        and_(
                            UserToLexicon.is_admin == True,
                            EntryToLexicon.rejected_by_admin == False,
                        ),
                    ),
                ),
                and_(Lexicon.is_public == True, EntryToLexicon.approved == True),
            )
        )

    # The following section handle the sign status of the entries.

    # If the user is logged in and want to see pending signs. This includes :
    # - the entries he authored and that are not yet approved

    # If logged-in AND pending only, NOT approved AND one of those conditions:
    # - user entries
    # - lexicon where user is member AND admin user
    if current_user and sign_status == "pending":
        entries_ids_statement = entries_ids_statement.join(Lexicon.members).where(
            or_(
                LexiconEntry.author_id == current_user.id,
                and_(
                    UserToLexicon.user_id == current_user.id,
                    UserToLexicon.is_admin == True,
                ),
            ),
            EntryToLexicon.approved == False,
            EntryToLexicon.rejected_by_admin == False,
        )
    elif current_user and sign_status == "approved":
        entries_ids_statement = entries_ids_statement.where(
            EntryToLexicon.approved == True,
        )

    entries_ids_statement = entries_ids_statement.group_by(LexiconEntry.id)
    subquery_alias = aliased(entries_ids_statement.subquery("entry_ids_scores"))
    count_statement = select(func.count(subquery_alias.c.id))
    final_statement = (
        select(LexiconEntry)
        .join(subquery_alias, LexiconEntry.id == subquery_alias.c.id)
        .options(
            joinedload(LexiconEntry.author),
            joinedload(LexiconEntry.words),
            selectinload(LexiconEntry.lexicons).joinedload(EntryToLexicon.lexicon),
        )
    )

    if sort_criterion == "relevance" and word_scores and filter_words:
        final_statement = final_statement.order_by(
            desc(subquery_alias.c.total_relevance_score),
            asc(subquery_alias.c.word_count),
        )
    elif sort_criterion == "author":
        final_statement = final_statement.join(LexiconEntry.author).order_by(
            asc(User.username),
            desc(subquery_alias.c.total_relevance_score),
            asc(subquery_alias.c.word_count),
        )
    elif sort_criterion == "lexicon":
        final_statement = (
            final_statement.join(LexiconEntry.lexicons)
            .join(EntryToLexicon.lexicon)
            .order_by(
                asc(Lexicon.name),
                desc(subquery_alias.c.total_relevance_score),
                asc(subquery_alias.c.word_count),
            )
        )

    return final_statement, count_statement


async def search_words_match(search: str) -> dict[str, float]:
    """
    Get the word matches from the Meilisearch index.
    """
    search = unidecode(search.strip().lower())
    logger.debug("Searching for words in Meilisearch: %s", search)
    # The Meilisearch client is synchronous: don't block the event loop.
    results = await asyncio.to_thread(
        meilisearch_client.get_index("words").search, search, {"showRankingScore": True}
    )
    word_search_results = [(hit["normalized"], hit["_rankingScore"]) for hit in results["hits"]]
    return {word: score for word, score in word_search_results}


async def search_lexicon_entries(
    page_nb: int,
    limit: int,
    search: str | None,
    lexicon_ids: list[str] | None,
    sort_criterion: str,
    own_only: bool,
    sign_status: str,
    current_user: UserSchema | None,
    session: AsyncSession,
) -> tuple[list[LexiconEntrySchema], int]:
    """
    TODO: search synonyms
    """
    page_nb = page_nb - 1
    filter_words = None
    word_scores = None
    if search is not None:
        word_scores = await search_words_match(search)
        filter_words = list(word_scores.keys())

    statement, count_statement = _get_lexicon_search_statement(
        filter_words=filter_words,
        word_scores=word_scores,
        filter_lexicon_ids=lexicon_ids,
        current_user=current_user,
        sort_criterion=sort_criterion,
        own_only=own_only,
        sign_status=sign_status,
    )
    n_entries = await session.scalar(count_statement)
    n_entry_pages = (n_entries + limit - 1) // limit

    offset = page_nb * limit
    paginated_statement = statement.offset(offset).limit(limit)
    entries_data = (await session.scalars(paginated_statement)).unique()

    entries = [
        lexicon_entry_service.get_entry_schema_from_entity(
            entity,
            word_scores=word_scores,
            current_user=current_user,
        )
        for entity in entries_data
    ]
    return entries, n_entry_pages

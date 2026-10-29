from sqlalchemy import Column, ForeignKey, Table

from .. import Base


entries_to_words = Table(
    "entries_to_words",
    Base.metadata,
    Column("lexicon_entry_id", ForeignKey("lexicon_entries.id"), primary_key=True),
    Column("word_id", ForeignKey("words.id"), primary_key=True),
)

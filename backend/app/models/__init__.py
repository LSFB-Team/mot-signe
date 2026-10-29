from sqlalchemy.orm import declarative_base


Base = declarative_base()

from .lexicon_model import Lexicon
from .user_model import User
from .word_model import Word
from .lexicon_entry_model import LexiconEntry
from .issue_model import Issue

from .associations import *

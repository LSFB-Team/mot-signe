class UnauthorizedLexiconOperationException(Exception):
    def __init__(self, message: str):
        super().__init__()
        self.message = message


class LexiconNotFoundException(Exception):
    def __init__(self, message: str):
        super().__init__()
        self.message = message


class NotMemberOfLexiconException(Exception):
    def __init__(self, message: str):
        super().__init__()
        self.message = message


class LexiconEntryNotFoundException(Exception):
    def __init__(self, message: str):
        super().__init__()
        self.message = message


class WordAlreadyAssociatedException(Exception):
    def __init__(self, message: str):
        super().__init__()
        self.message = message

class UserAlreadyExistsException(Exception):
    def __init__(self, message: str):
        super().__init__()
        self.message = message


class EmailAdressAlreadyInUseException(Exception):
    def __init__(self, message: str):
        super().__init__()
        self.message = message


class UserNotFoundException(Exception):
    def __init__(self, message: str):
        super().__init__()
        self.message = message


class OldPasswordDoesNotMatch(Exception):
    def __init__(self, message: str):
        super().__init__()
        self.message = message

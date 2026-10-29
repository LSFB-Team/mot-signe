
class GroupMembershipNotFoundException(Exception):
    def __init__(self, message: str):
        super().__init__()
        self.message = message


class GroupNotFoundException(Exception):
    def __init__(self, message: str):
        super().__init__()
        self.message = message


class NotMemberOfGroupException(Exception):
    def __init__(self, message: str):
        super().__init__()
        self.message = message

class InvalidVideoException(Exception):
    """The uploaded file is not a video that can be processed."""

    def __init__(self, message: str):
        super().__init__(message)
        self.message = message


class MediaServiceUnavailableException(Exception):
    """The media service (ffmpeg conversions) is unreachable or failed."""

    def __init__(self, message: str):
        super().__init__(message)
        self.message = message

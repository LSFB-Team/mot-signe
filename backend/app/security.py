import base64
import hashlib

import bcrypt
from fastapi.security import OAuth2PasswordBearer


# OAuth2 schemes for dependency injection in your routes
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/generate/access_token")
oauth2_optional_scheme = OAuth2PasswordBearer(
    tokenUrl="auth/generate/access_token", auto_error=False
)

def verify_hash(plain_password: str, hashed_password: str) -> bool:
    """Verifies a plain password against the custom hashed password."""
    password_to_check = base64.b64encode(
        hashlib.sha256(plain_password.encode("utf-8")).digest()
    )
    return bcrypt.checkpw(password_to_check, hashed_password.encode("utf-8"))


def get_hash(password: str) -> str:
    """Hashes a password using the custom sha256 -> b64 -> bcrypt method."""
    hashed_part = base64.b64encode(hashlib.sha256(password.encode("utf-8")).digest())
    return bcrypt.hashpw(hashed_part, bcrypt.gensalt()).decode("utf-8")
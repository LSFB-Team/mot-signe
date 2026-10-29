from pydantic import BaseModel


class GenerateAccessTokenSchema(BaseModel):
    username_or_email: str
    password: str


class TokenSchema(BaseModel):
    access_token: str
    token_type: str


class TokenDataSchema(BaseModel):
    user_id: str

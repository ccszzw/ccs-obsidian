from datetime import datetime

from pydantic import BaseModel


class WxLoginRequest(BaseModel):
    code: str


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserOut(BaseModel):
    id: int
    openid: str
    nickname: str
    avatar_url: str
    role: str
    status: str

    model_config = {"from_attributes": True}

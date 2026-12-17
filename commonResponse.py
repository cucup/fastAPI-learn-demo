# 引入pydantic依赖
from pydantic import BaseModel
from entity import UserInfo


class UserResponse(BaseModel):
    ok: bool
    data: object
    message: str

def build_response(result: UserInfo.UserInfo | list | None) -> UserResponse:
    if isinstance(result, list):
        return UserResponse(ok=False, data=None, message='\n'.join(result))
    return UserResponse(ok=True, data=result, message="ok")
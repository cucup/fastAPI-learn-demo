from fastapi import APIRouter
from entity import UserInfo
import commonResponse

router = APIRouter(prefix="/user",tags=["用户"])

@router.post("/user_info", response_model=commonResponse.UserResponse)
async def user_info(user: UserInfo.UserInfo):
    return commonResponse.build_response(user)
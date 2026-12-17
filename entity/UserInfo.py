from pydantic import BaseModel,EmailStr,Field,field_validator
# 并非模型参数都是required， 这里引入可选的
from typing import Optional, Any
from datetime import date
import json
import re

# 创建pydantic Model， 用来校验xxx系统的输入
class UserInfo(BaseModel):
    name: str
    email: EmailStr
    mobile: str = Field(
        # 字段描述
        description="11-digit chinese mobile number"
    )
    query: str
    order_id: Optional[int] = Field(
        # 默认值
        None,
        # 字段描述
        description="5-digit order number (cannot start with 0)",
        # 取值范围
        ge=10000,
        le=99999
    )
    purchase_date: Optional[date] = Field(
        # 默认值
        None,
        # 字段描述
        description="datetime not greather than now"
    )

    @field_validator("mobile", mode="before")
    @classmethod
    def check_mobile(cls, value: Any) -> Any:
        if value is None:
            raise ValueError(f"{value} 未识别到手机号")
        value = str(value)
        if not re.fullmatch(r"1[3-9]\d{9}", value):
            raise ValueError(f"{value} 不是合法的大陆手机号")
        return value

    @field_validator("purchase_date")
    @classmethod
    def check_date(cls, value: date | None) -> date | None:
        if value is None:
            return value
        if value < date(1970, 1, 1) or value > date.today():
            raise ValueError(f"{value} 不在 1970-01-01 至今天 之间")
        return value

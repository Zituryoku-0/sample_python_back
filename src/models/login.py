from pydantic import BaseModel, ConfigDict, Field


class LoginRequest(BaseModel):
    user_id: str = Field(alias="userId")
    password: str

    model_config = ConfigDict(populate_by_name=True)


class ResponseInfo(BaseModel):
    code: str
    message: str


class LoginData(BaseModel):
    user_id: str = Field(alias="userId")
    user_name: str = Field(alias="userName")
    login_check: bool = Field(alias="loginCheck")
    message: str

    model_config = ConfigDict(populate_by_name=True)


class LoginResponse(BaseModel):
    response_info: ResponseInfo = Field(alias="responseInfo")
    data: LoginData

    model_config = ConfigDict(populate_by_name=True)

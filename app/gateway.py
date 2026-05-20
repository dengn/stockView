from typing import Literal

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field, field_validator

from .client import WeComClient
from .deps import get_client

router = APIRouter(prefix="/wecom", tags=["通用网关"])


class CallReq(BaseModel):
    """通用调用任意企业微信服务端接口。

    内核已处理 access_token 的获取/缓存/刷新,这里只需填业务路径与参数。
    """

    method: Literal["GET", "POST"] = "POST"
    path: str = Field(
        ...,
        description="企业微信 API 路径,必须以 /cgi-bin/ 开头",
        examples=["/cgi-bin/department/list"],
    )
    params: dict | None = Field(None, description="URL query 参数(无需带 access_token)")
    body: dict | None = Field(None, description="POST 请求体")
    secret_key: Literal["app", "contacts"] = Field(
        "app", description="使用哪个 secret 取 token"
    )

    @field_validator("path")
    @classmethod
    def _path_must_be_cgi_bin(cls, v: str) -> str:
        # 限制为 /cgi-bin/ 路径,避免被用来请求企业微信以外的主机
        if not v.startswith("/cgi-bin/"):
            raise ValueError("path 必须以 /cgi-bin/ 开头")
        return v


@router.post("/call", summary="通用网关:调用任意企业微信服务端接口")
async def call(req: CallReq, client: WeComClient = Depends(get_client)):
    return await client.call(
        req.method,
        req.path,
        params=req.params,
        json=req.body,
        secret_key=req.secret_key,
    )

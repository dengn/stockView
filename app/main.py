import os
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, RedirectResponse

from .client import WeComClient, WeComError
from .config import get_settings
from .domains import calendar, contacts, meeting, wedoc, wedrive
from .gateway import router as gateway_router

DESCRIPTION = """
企业微信数据打通 PoC。

统一鉴权:`corpid + secret` 换 `access_token`(自动缓存/刷新),再带 token 调各域接口。

- **通用网关** `/wecom/call`:调用任意企业微信服务端接口
- **通讯录** `/contacts/*`、**微盘** `/wedrive/*`、**文档** `/wedoc/*`、**会议** `/meeting/*`、**日历日程** `/calendar/*`

在 `.env` 中填好 `WECOM_CORP_ID` / `WECOM_APP_SECRET`(及可选的 `WECOM_CONTACTS_SECRET`)后即可联调。
"""


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.wecom = WeComClient(get_settings())
    try:
        yield
    finally:
        await app.state.wecom.aclose()


app = FastAPI(
    title="企业微信数据打通 PoC",
    description=DESCRIPTION,
    version="0.1.0",
    lifespan=lifespan,
)


@app.exception_handler(WeComError)
async def wecom_error_handler(request: Request, exc: WeComError):
    # 配置缺失等本地错误用负码 -> 500;企业微信业务错误 -> 502(上游拒绝)
    status_code = 500 if exc.errcode < 0 else 502
    return JSONResponse(
        status_code=status_code,
        content={"errcode": exc.errcode, "errmsg": exc.errmsg, "path": exc.path},
    )


@app.get("/", include_in_schema=False)
async def root():
    return RedirectResponse(url="/docs")


@app.get("/healthz", tags=["运维"], summary="健康检查 + 配置自检")
async def healthz():
    s = get_settings()
    return {
        "status": "ok",
        "corp_id_set": bool(s.corp_id),
        "app_secret_set": bool(s.app_secret),
        "contacts_secret_set": bool(s.contacts_secret),
        "base_url": s.base_url,
    }


app.include_router(gateway_router)
app.include_router(contacts.router)
app.include_router(wedrive.router)
app.include_router(wedoc.router)
app.include_router(meeting.router)
app.include_router(calendar.router)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host=os.getenv("HOST", "0.0.0.0"),
        port=int(os.getenv("PORT", "8000")),
        reload=True,
    )

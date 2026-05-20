import asyncio
import time
from dataclasses import dataclass

import httpx

from .config import Settings

# token 过期前提前刷新的余量(秒)
_TOKEN_REFRESH_MARGIN = 300
# 命中这些错误码说明 token 失效,强制刷新后重试一次
_TOKEN_INVALID_CODES = {40014, 42001}
# 配置缺失等本地错误用负数码,便于和企业微信官方错误码区分
_CONFIG_ERROR = -1


class WeComError(Exception):
    """企业微信接口返回 errcode != 0,或本地配置错误时抛出。"""

    def __init__(self, errcode: int, errmsg: str, path: str):
        self.errcode = errcode
        self.errmsg = errmsg
        self.path = path
        super().__init__(f"WeCom API error {errcode} at {path}: {errmsg}")


@dataclass
class _Token:
    value: str
    expires_at: float


class WeComClient:
    """企业微信服务端 API 客户端。

    职责:按 secret 缓存并自动刷新 access_token、统一拼接 token、
    透传业务错误。token 按 secret 分别缓存,因此可同时支持
    通讯录同步 secret 与自建应用 secret。
    """

    def __init__(self, settings: Settings):
        self._settings = settings
        self._secrets = settings.secrets
        self._http = httpx.AsyncClient(
            base_url=settings.base_url.rstrip("/"), timeout=10.0
        )
        self._tokens: dict[str, _Token] = {}
        self._locks: dict[str, asyncio.Lock] = {}

    async def aclose(self) -> None:
        await self._http.aclose()

    # ---- token 管理 ----

    def _resolve_secret(self, secret_key: str) -> str:
        secret = self._secrets.get(secret_key)
        if not secret:
            raise WeComError(
                _CONFIG_ERROR,
                f"secret '{secret_key}' 未配置,请在 .env 中设置对应凭证",
                "/cgi-bin/gettoken",
            )
        return secret

    def _lock_for(self, secret: str) -> asyncio.Lock:
        lock = self._locks.get(secret)
        if lock is None:
            lock = self._locks[secret] = asyncio.Lock()
        return lock

    def _is_valid(self, token: _Token | None, now: float) -> bool:
        return token is not None and token.expires_at - _TOKEN_REFRESH_MARGIN > now

    async def _get_token(self, secret: str, *, force: bool = False) -> str:
        now = time.monotonic()
        if not force and self._is_valid(self._tokens.get(secret), now):
            return self._tokens[secret].value
        # 双重检查:避免并发请求同时去换 token
        async with self._lock_for(secret):
            now = time.monotonic()
            if not force and self._is_valid(self._tokens.get(secret), now):
                return self._tokens[secret].value
            resp = await self._http.get(
                "/cgi-bin/gettoken",
                params={"corpid": self._settings.corp_id, "corpsecret": secret},
            )
            resp.raise_for_status()
            data = resp.json()
            if data.get("errcode", 0) != 0:
                raise WeComError(
                    data["errcode"], data.get("errmsg", ""), "/cgi-bin/gettoken"
                )
            self._tokens[secret] = _Token(
                value=data["access_token"],
                expires_at=now + data.get("expires_in", 7200),
            )
            return self._tokens[secret].value

    # ---- 通用调用 ----

    async def call(
        self,
        method: str,
        path: str,
        *,
        params: dict | None = None,
        json: dict | None = None,
        secret_key: str = "app",
    ) -> dict:
        secret = self._resolve_secret(secret_key)
        return await self._request(
            method, path, params=params, json=json, secret=secret
        )

    async def _request(
        self,
        method: str,
        path: str,
        *,
        params: dict | None,
        json: dict | None,
        secret: str,
        _retried: bool = False,
    ) -> dict:
        token = await self._get_token(secret)
        query = dict(params or {})
        query["access_token"] = token
        resp = await self._http.request(method, path, params=query, json=json)
        resp.raise_for_status()
        data = resp.json()
        errcode = data.get("errcode", 0)
        if errcode in _TOKEN_INVALID_CODES and not _retried:
            await self._get_token(secret, force=True)
            return await self._request(
                method, path, params=params, json=json, secret=secret, _retried=True
            )
        if errcode != 0:
            raise WeComError(errcode, data.get("errmsg", ""), path)
        return data

    async def get(
        self, path: str, *, params: dict | None = None, secret_key: str = "app"
    ) -> dict:
        return await self.call("GET", path, params=params, secret_key=secret_key)

    async def post(
        self,
        path: str,
        *,
        json: dict | None = None,
        params: dict | None = None,
        secret_key: str = "app",
    ) -> dict:
        return await self.call(
            "POST", path, params=params, json=json, secret_key=secret_key
        )

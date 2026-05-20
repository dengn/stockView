from fastapi import Request

from .client import WeComClient


def get_client(request: Request) -> WeComClient:
    """从应用状态取共享的 WeComClient(在 lifespan 中创建)。"""
    return request.app.state.wecom

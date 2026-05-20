from fastapi import APIRouter, Depends, Query

from ..client import WeComClient
from ..deps import get_client

router = APIRouter(prefix="/contacts", tags=["通讯录"])

# 通讯录读取使用 contacts secret(通讯录同步 secret;未单独配置时回退到 app secret)
_SECRET = "contacts"


@router.get("/departments", summary="获取部门列表")
async def list_departments(
    id: int | None = Query(None, description="部门 ID,留空拉取全部"),
    client: WeComClient = Depends(get_client),
):
    params = {"id": id} if id is not None else None
    return await client.get(
        "/cgi-bin/department/list", params=params, secret_key=_SECRET
    )


@router.get("/departments/{department_id}/users", summary="获取部门成员(含详情)")
async def list_department_users(
    department_id: int,
    fetch_child: int = Query(0, ge=0, le=1, description="1=递归子部门"),
    client: WeComClient = Depends(get_client),
):
    # 注:user/list 在部分企业已被收敛,如返回权限错误可改用 user/list_id(见 README)
    return await client.get(
        "/cgi-bin/user/list",
        params={"department_id": department_id, "fetch_child": fetch_child},
        secret_key=_SECRET,
    )


@router.get("/users/{userid}", summary="获取成员详情")
async def get_user(userid: str, client: WeComClient = Depends(get_client)):
    return await client.get(
        "/cgi-bin/user/get", params={"userid": userid}, secret_key=_SECRET
    )


@router.get("/tags", summary="获取标签列表")
async def list_tags(client: WeComClient = Depends(get_client)):
    return await client.get("/cgi-bin/tag/list", secret_key=_SECRET)

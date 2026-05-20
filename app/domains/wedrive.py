from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from ..client import WeComClient
from ..deps import get_client

router = APIRouter(prefix="/wedrive", tags=["微盘"])


class SpaceInfoReq(BaseModel):
    userid: str = Field(..., description="操作者 userid(需在该空间有权限)")
    spaceid: str = Field(..., description="空间 spaceid")


class FileListReq(BaseModel):
    userid: str = Field(..., description="操作者 userid")
    spaceid: str = Field(..., description="空间 spaceid")
    fatherid: str | None = Field(None, description="父目录 fileid,根目录可不填")
    sort_type: int = Field(1, description="排序方式:1=按名称…(详见官方文档)")
    start: int = Field(0, ge=0, description="分页起始")
    limit: int = Field(100, ge=1, le=1000, description="每页数量")


@router.post("/space/info", summary="获取空间信息")
async def space_info(req: SpaceInfoReq, client: WeComClient = Depends(get_client)):
    return await client.post("/cgi-bin/wedrive/space_info", json=req.model_dump())


@router.post("/files", summary="获取空间文件列表")
async def list_files(req: FileListReq, client: WeComClient = Depends(get_client)):
    return await client.post(
        "/cgi-bin/wedrive/file_list", json=req.model_dump(exclude_none=True)
    )

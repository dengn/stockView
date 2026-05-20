from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from ..client import WeComClient
from ..deps import get_client

router = APIRouter(prefix="/wedoc", tags=["文档"])


class DocReq(BaseModel):
    docid: str = Field(..., description="文档 docid")


@router.post("/base-info", summary="获取文档基础信息")
async def base_info(req: DocReq, client: WeComClient = Depends(get_client)):
    return await client.post(
        "/cgi-bin/wedoc/get_doc_base_info", json=req.model_dump()
    )


@router.post("/content", summary="获取在线文档内容")
async def content(req: DocReq, client: WeComClient = Depends(get_client)):
    # 在线文档取内容;智能表格请用 /cgi-bin/wedoc/smartsheet/* 系列(可走通用网关)
    return await client.post("/cgi-bin/wedoc/document/get", json=req.model_dump())

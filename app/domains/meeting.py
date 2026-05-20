from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from ..client import WeComClient
from ..deps import get_client

router = APIRouter(prefix="/meeting", tags=["会议"])


class UserMeetingReq(BaseModel):
    userid: str = Field(..., description="成员 userid")
    cursor: str | None = Field(None, description="分页游标")
    limit: int = Field(100, ge=1, le=100, description="每页数量")
    begin_time: int | None = Field(None, description="起始时间(秒级时间戳)")
    end_time: int | None = Field(None, description="结束时间(秒级时间戳)")


class MeetingInfoReq(BaseModel):
    meetingid: str = Field(..., description="会议 meetingid")


@router.post("/user-meetings", summary="获取成员的会议 ID 列表")
async def user_meetings(req: UserMeetingReq, client: WeComClient = Depends(get_client)):
    return await client.post(
        "/cgi-bin/meeting/get_user_meetingid",
        json=req.model_dump(exclude_none=True),
    )


@router.post("/info", summary="获取会议详情")
async def meeting_info(req: MeetingInfoReq, client: WeComClient = Depends(get_client)):
    return await client.post("/cgi-bin/meeting/get_info", json=req.model_dump())

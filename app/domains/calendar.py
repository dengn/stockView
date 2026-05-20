from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from ..client import WeComClient
from ..deps import get_client

router = APIRouter(prefix="/calendar", tags=["日历日程"])


class CalendarGetReq(BaseModel):
    cal_id_list: list[str] = Field(..., description="日历 ID 列表")


class ScheduleGetReq(BaseModel):
    schedule_id_list: list[str] = Field(..., description="日程 ID 列表")


class ScheduleByCalendarReq(BaseModel):
    cal_id: str = Field(..., description="日历 ID")
    offset: int = Field(0, ge=0, description="分页起始")
    limit: int = Field(500, ge=1, le=1000, description="每页数量")


@router.post("/get", summary="获取日历详情")
async def get_calendars(req: CalendarGetReq, client: WeComClient = Depends(get_client)):
    return await client.post("/cgi-bin/oa/calendar/get", json=req.model_dump())


@router.post("/schedules/get", summary="获取日程详情")
async def get_schedules(req: ScheduleGetReq, client: WeComClient = Depends(get_client)):
    return await client.post("/cgi-bin/oa/schedule/get", json=req.model_dump())


@router.post("/schedules/by-calendar", summary="获取日历下的日程列表")
async def schedules_by_calendar(
    req: ScheduleByCalendarReq, client: WeComClient = Depends(get_client)
):
    return await client.post(
        "/cgi-bin/oa/schedule/get_by_calendar", json=req.model_dump()
    )

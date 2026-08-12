# backend/events.py
from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel
from sqlalchemy.orm import Session
from calendar_service import range_for_period

from database import get_db
from models import User, Calendar
from calendar_service import build_credentials, fetch_all_events, default_time_range
from cache import events_cache
from auth import get_current_user   # ← 調整
from models import User, Calendar, Keyword
from extraction import default_extractor

router = APIRouter(prefix="/api", tags=["events"])


class EventOut(BaseModel):
    id: str
    calendar_id: str
    title: str
    description: str = ""
    start: str | None = None
    end: str | None = None
    all_day: bool = False
    location: str = ""
    is_related: bool = False


# 表示対象カレンダーの予定一覧を取得する（キャッシュがあればそれを返し、なければGoogle Calendar APIから取得する）
@router.get("/events", response_model=list[EventOut])
async def get_events(period: str = Query("week", pattern="^(today|week|month)$"),   # ★追加day5
                     user: User = Depends(get_current_user),
                     db: Session = Depends(get_db)):
    active = db.query(Calendar).filter(
        Calendar.user_id == user.id, Calendar.is_active == True
    ).all()
    calendar_ids = [c.calendar_id for c in active]
    if not calendar_ids:
        return []

    cache_key = f"events:{user.id}:{period}:{','.join(sorted(calendar_ids))}"
    cached = events_cache.get(cache_key)
    if cached is not None:
        print("cache HIT")
        return cached
    else:
        print("cache MISS -> Google API")
        creds = build_credentials(user.refresh_token)
        time_min, time_max = range_for_period(period) 
        events = await fetch_all_events(creds, calendar_ids, time_min, time_max)
        events_cache.set(cache_key, events)   # ★判定前の状態で保存

    # print("cache MISS -> Google API")
    # creds = build_credentials(user.refresh_token)
    # time_min, time_max = default_time_range()
    # events = await fetch_all_events(creds, calendar_ids, time_min, time_max)
    # events_cache.set(cache_key, events)
    # return events
    keywords = [k.keyword for k in
                db.query(Keyword).filter(Keyword.user_id == user.id).all()]
    return default_extractor.annotate(events, keywords)   # ★キャッシュの外で判定
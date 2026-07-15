# backend/calendars.py
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from database import get_db
from models import User, Calendar
from calendar_service import build_credentials, list_calendars
from cache import events_cache
# ↓ Day2で /me に使った現在ユーザー取得の依存関数をimport
from auth import get_current_user   # ← 定義場所に合わせて調整

router = APIRouter(prefix="/api/calendars", tags=["calendars"])


class CalendarOut(BaseModel):
    calendar_id: str
    display_name: str
    primary: bool = False
    is_active: bool = False


class ActiveCalendarsIn(BaseModel):
    calendar_ids: list[str]


# ログイン中ユーザーがGoogleに持つカレンダー一覧を取得し、表示対象になっているものにフラグを立てて返す
@router.get("", response_model=list[CalendarOut])
async def get_calendars(user: User = Depends(get_current_user),
                        db: Session = Depends(get_db)):
    creds = build_credentials(user.refresh_token)
    google_cals = await list_calendars(creds)

    active_ids = {
        c.calendar_id for c in
        db.query(Calendar).filter(
            Calendar.user_id == user.id, Calendar.is_active == True
        ).all()
    }
    return [
        CalendarOut(**c, is_active=c["calendar_id"] in active_ids)
        for c in google_cals
    ]


# 表示対象にするカレンダーの選択を保存する（既存の選択は一旦全消しして入れ直す）
@router.post("/active")
async def set_active_calendars(payload: ActiveCalendarsIn,
                               user: User = Depends(get_current_user),
                               db: Session = Depends(get_db)):
    # 表示名も残したいので一覧を引き直す
    name_map = {c["calendar_id"]: c["display_name"]
                for c in await list_calendars(build_credentials(user.refresh_token))}

    # いったん全消しして選択分を入れ直す簡易実装
    db.query(Calendar).filter(Calendar.user_id == user.id).delete()
    for cid in payload.calendar_ids:
        db.add(Calendar(user_id=user.id, calendar_id=cid,
                        display_name=name_map.get(cid, cid), is_active=True))
    db.commit()

    events_cache.clear()   # 選択が変わったのでキャッシュを破棄
    return {"saved": len(payload.calendar_ids)}
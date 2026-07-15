# backend/calendar_service.py
import os
import asyncio
from datetime import datetime, timedelta, timezone

from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

from crypto import decrypt   # Day2で作った復号関数

TOKEN_URI = "https://oauth2.googleapis.com/token"
SCOPES = ["https://www.googleapis.com/auth/calendar.readonly"]


def build_credentials(encrypted_refresh_token: str) -> Credentials:
    """DBの暗号化リフレッシュトークンから認証情報を復元。
    token=None でも、リクエスト時にライブラリが自動でアクセストークンを更新する。"""
    return Credentials(
        token=None,
        refresh_token=decrypt(encrypted_refresh_token),
        token_uri=TOKEN_URI,
        client_id=os.getenv("GOOGLE_CLIENT_ID"),
        client_secret=os.getenv("GOOGLE_CLIENT_SECRET"),
        scopes=SCOPES,
    )


def _service(creds: Credentials):
    return build("calendar", "v3", credentials=creds, cache_discovery=False)


# --- 同期の実処理（スレッドで動かす） ---

def _list_calendars_sync(creds: Credentials) -> list[dict]:
    result = _service(creds).calendarList().list().execute()
    return [
        {
            "calendar_id": it["id"],
            "display_name": it.get("summaryOverride") or it.get("summary", it["id"]),
            "primary": it.get("primary", False),
        }
        for it in result.get("items", [])
    ]


def _fetch_events_sync(creds, calendar_id, time_min, time_max) -> list[dict]:
    result = _service(creds).events().list(
        calendarId=calendar_id,
        timeMin=time_min,
        timeMax=time_max,
        singleEvents=True,      # 繰り返し予定を1件ずつ展開
        orderBy="startTime",
        maxResults=250,
    ).execute()

    events = []
    for ev in result.get("items", []):
        start, end = ev.get("start", {}), ev.get("end", {})
        events.append({
            "id": ev.get("id"),
            "calendar_id": calendar_id,
            "title": ev.get("summary", "(タイトルなし)"),
            "description": ev.get("description", ""),
            "start": start.get("dateTime") or start.get("date"),
            "end": end.get("dateTime") or end.get("date"),
            "all_day": "date" in start,   # 終日予定は date のみ
            "location": ev.get("location", ""),
        })
    return events


# --- 非同期ラッパー（ルーターから呼ぶ） ---

async def list_calendars(creds) -> list[dict]:
    return await asyncio.to_thread(_list_calendars_sync, creds)


async def fetch_all_events(creds, calendar_ids, time_min, time_max) -> list[dict]:
    """複数カレンダーを並列取得して1つのリストにマージする。"""
    tasks = [
        asyncio.to_thread(_fetch_events_sync, creds, cid, time_min, time_max)
        for cid in calendar_ids
    ]
    results = await asyncio.gather(*tasks, return_exceptions=True)

    merged = []
    for cid, res in zip(calendar_ids, results):
        if isinstance(res, Exception):
            # 1カレンダーの失敗で全体を止めない
            print(f"[calendar {cid}] fetch failed: {res}")
            continue
        merged.extend(res)

    merged.sort(key=lambda e: e["start"] or "")
    return merged


def default_time_range() -> tuple[str, str]:
    """検証用の暫定期間：今から1週間。期間フィルタはDay5で拡張。"""
    now = datetime.now(timezone.utc)
    return now.isoformat(), (now + timedelta(days=7)).isoformat()
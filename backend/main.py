import os
from dotenv import load_dotenv
load_dotenv()  # importより前に.envを読み込む

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.sessions import SessionMiddleware

from database import Base, engine
from auth import router as auth_router
import models  # Calendar を create_all の対象に含めるため import しておく
import calendars, events
import keywords


Base.metadata.create_all(bind=engine)  # DBエンジンを用いてテーブルを作成（存在しなければ）

app = FastAPI()

IS_PROD = os.environ.get("ENV") == "production"
app.add_middleware(
    SessionMiddleware,
    secret_key=os.environ["SESSION_SECRET"],
    same_site="none" if IS_PROD else "lax",
    https_only=IS_PROD,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[os.environ["FRONTEND_URL"]],
    allow_credentials=True,   # Cookieを送るため必須
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(calendars.router) # カレンダー関連のAPI
app.include_router(events.router) # 予定関連のAPI
app.include_router(keywords.router) # キーワード関連のAPI

# サーバーが起動しているか確認するためのヘルスチェック用
@app.get("/health")
def health():
    return {"status": "ok"}
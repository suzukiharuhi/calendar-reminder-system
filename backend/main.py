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


Base.metadata.create_all(bind=engine)  # app.dbとusersテーブルを作成

app = FastAPI()

app.add_middleware(SessionMiddleware, secret_key=os.environ["SESSION_SECRET"])
app.add_middleware(
    CORSMiddleware,
    allow_origins=[os.environ["FRONTEND_URL"]],
    allow_credentials=True,   # Cookieを送るため必須
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(calendars.router)
app.include_router(events.router)
app.include_router(keywords.router)

# サーバーが起動しているか確認するためのヘルスチェック用
@app.get("/health")
def health():
    return {"status": "ok"}
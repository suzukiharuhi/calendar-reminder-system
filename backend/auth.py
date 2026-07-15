import os
from fastapi import APIRouter, Request, Depends, HTTPException
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from google_auth_oauthlib.flow import Flow
from google.oauth2 import id_token
from google.auth.transport import requests as google_requests

from database import get_db
from models import User
from crypto import encrypt

# localhostのhttpでOAuthを通すための開発用フラグ
os.environ["OAUTHLIB_INSECURE_TRANSPORT"] = "1"
# Googleが返すスコープ順の差異で例外が出るのを防ぐ
os.environ["OAUTHLIB_RELAX_TOKEN_SCOPE"] = "1"

router = APIRouter()


def get_current_user(request: Request, db: Session = Depends(get_db)) -> User:
    user_id = request.session.get("user_id")
    if not user_id:
        raise HTTPException(status_code=401, detail="Not authenticated")
    user = db.get(User, user_id)
    if user is None:
        request.session.pop("user_id", None)
        raise HTTPException(status_code=401, detail="Not authenticated")
    return user

SCOPES = [
    "https://www.googleapis.com/auth/calendar.readonly",  # 読み取り専用（最小権限）
    "openid",
    "https://www.googleapis.com/auth/userinfo.email",
]

def build_flow() -> Flow:
    return Flow.from_client_config(
        {
            "web": {
                "client_id": os.environ["GOOGLE_CLIENT_ID"],
                "client_secret": os.environ["GOOGLE_CLIENT_SECRET"],
                "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                "token_uri": "https://oauth2.googleapis.com/token",
                "redirect_uris": [os.environ["GOOGLE_REDIRECT_URI"]],
            }
        },
        scopes=SCOPES,
        redirect_uri=os.environ["GOOGLE_REDIRECT_URI"],
    )

# Google OAuthのログイン開始用。呼ぶとGoogleの同意画面にリダイレクトする
@router.get("/api/auth/google")
def auth_google(request: Request):
    flow = build_flow()
    auth_url, state = flow.authorization_url(
        access_type="offline",     # リフレッシュトークンを得るため
        include_granted_scopes="true",
        prompt="consent",          # 毎回同意させ、確実にrefresh_tokenを受け取る
    )
    request.session["oauth_state"] = state  # CSRF対策として保持
    request.session["code_verifier"] = flow.code_verifier  # PKCE検証用に保持
    return RedirectResponse(auth_url)

# Google認証後のコールバック用。認可コードをトークンに交換し、ユーザーをDBに登録/更新してセッションを発行する
@router.get("/api/auth/callback")
def auth_callback(request: Request, db: Session = Depends(get_db)):
    # stateの簡易検証
    if request.query_params.get("state") != request.session.get("oauth_state"):
        return RedirectResponse(os.environ["FRONTEND_URL"] + "/?error=state")

    flow = build_flow()
    flow.code_verifier = request.session.get("code_verifier")  # PKCE: 認可時と同じverifierを使う
    flow.fetch_token(authorization_response=str(request.url))
    creds = flow.credentials

    # id_tokenからユーザー情報（google_id, email）を取得
    idinfo = id_token.verify_oauth2_token(
        creds.id_token, google_requests.Request(), os.environ["GOOGLE_CLIENT_ID"]
    )
    google_id = idinfo["sub"]
    email = idinfo.get("email", "")

    # 既存ユーザーなら更新、なければ作成（アップサート）
    user = db.query(User).filter_by(google_id=google_id).first()
    if user is None:
        user = User(google_id=google_id, email=email)
        db.add(user)

    # refresh_tokenは初回同意時のみ返る場合があるので、来たときだけ更新
    if creds.refresh_token:
        user.refresh_token = encrypt(creds.refresh_token)
    db.commit()

    request.session["user_id"] = user.id
    return RedirectResponse(os.environ["FRONTEND_URL"] + "/")

# ログイン状態の確認用（フロントの動作確認に使う）
@router.get("/api/me")
def me(request: Request, db: Session = Depends(get_db)):
    user_id = request.session.get("user_id")
    if not user_id:
        return {"authenticated": False}
    user = db.get(User, user_id)
    if user is None:
        # セッションは残っているがDBにユーザーがいない（DB作り直し等）
        request.session.pop("user_id", None)
        return {"authenticated": False}
    return {"authenticated": True, "email": user.email}
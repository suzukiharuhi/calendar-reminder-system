# カレンダー統合リマインドシステム

## デモ

- フロントエンド（本番）: https://calendar-reminder-system.vercel.app
- バックエンドAPI（本番）: https://calendar-reminder-backend.onrender.com

<img width="3181" height="1452" alt="Image" src="https://github.com/user-attachments/assets/dacded3b-4071-4632-a140-636a6a9d3c42" />

## 概要

複数のGoogleカレンダー（研究室カレンダー・個人カレンダーなど）を横断して取得し、登録したキーワードをもとに「自分に関係のある予定」を自動抽出して一覧表示するWebアプリです。予定が多いカレンダーの中から自分に関係するものだけを見つけやすくします。

## 主な機能

- Google OAuth2.0ログイン（読み取り専用スコープ）
- 複数カレンダーの横断取得・選択設定
- キーワード登録による関連予定の自動抽出
- 関連予定／その他の予定を分けたダッシュボード表示
- 期間（今日・今週・今月）／カレンダー別フィルタ

## 技術スタック

| レイヤー | 技術 |
| --- | --- |
| フロントエンド | React 19 + Vite |
| バックエンド | Python + FastAPI |
| 認証 | Google OAuth 2.0（`calendar.readonly`） |
| データベース | SQLite + SQLAlchemy |
| 外部API | Google Calendar API |
| ホスティング | フロントエンド: Vercel / バックエンド: Render |

## システム構成

```
Frontend (React/Vite, Vercel) → Backend (FastAPI, Render) → Database (SQLite)
                                        ↓
                                Google Calendar API
```

## ディレクトリ構成

```
calendar-reminder-system/
├── backend/
│   ├── main.py            # エントリーポイント
│   ├── auth.py            # OAuth2.0ログイン・コールバック
│   ├── calendars.py       # カレンダー一覧取得・選択保存API
│   ├── events.py          # 予定統合取得API
│   ├── keywords.py        # キーワードCRUD API
│   ├── calendar_service.py# Google Calendar APIラッパー
│   ├── extraction/        # 関連予定の抽出ロジック
│   └── requirements.txt
└── frontend/
    └── src/
        ├── App.jsx
        ├── Dashboard.jsx
        └── Settings.jsx
```

## セットアップ手順（ローカル）

### 前提

- Node.js v18以上 / npm v9以上
- Python 3.10以上
- Google Cloud ConsoleでOAuthクライアント発行済みであること（リダイレクトURIに `http://localhost:8000/api/auth/callback` を登録）

### バックエンド

```bash
cd backend
python3 -m venv venv
source venv/bin/activate      # Windowsは venv\Scripts\activate
pip install -r requirements.txt
# .env を作成し環境変数を設定（下記「環境変数一覧」参照）
uvicorn main:app --reload
```

### フロントエンド

```bash
cd frontend
npm install
# .env を作成し VITE_API_BASE_URL を設定
npm run dev
```

`http://localhost:5173` にアクセスし、「Googleでログイン」から動作確認できます。

## 環境変数一覧

| 変数名 | 配置場所 | 内容 |
| --- | --- | --- |
| `GOOGLE_CLIENT_ID` | backend | Google OAuthクライアントID |
| `GOOGLE_CLIENT_SECRET` | backend | Google OAuthクライアントシークレット |
| `GOOGLE_REDIRECT_URI` | backend | OAuthコールバックURL |
| `SESSION_SECRET` | backend | セッションCookie署名用の秘密鍵 |
| `FERNET_KEY` | backend | リフレッシュトークン暗号化用の鍵 |
| `FRONTEND_URL` | backend | CORS許可オリジン／ログイン後のリダイレクト先 |
| `ENV` | backend | `production` でCookieを `SameSite=None; Secure` に切り替え |
| `VITE_API_BASE_URL` | frontend | バックエンドAPIのベースURL |

from sqlalchemy import Column, Integer, String, Boolean, ForeignKey
from database import Base

# Googleにログインしたユーザーの情報を保存するテーブル
class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    google_id = Column(String, unique=True, index=True)
    email = Column(String)
    refresh_token = Column(String)  # 暗号化して保存

# 表示対象カレンダーの情報を保存するテーブル（ユーザー指定）
class Calendar(Base):
    __tablename__ = "calendars"

    id           = Column(Integer, primary_key=True)
    user_id      = Column(Integer, ForeignKey("users.id"), nullable=False)
    calendar_id  = Column(String, nullable=False)   # Google側のカレンダーID
    display_name = Column(String, nullable=False)
    is_active    = Column(Boolean, default=True, nullable=False)

# 通知キーワードの情報を保存するテーブル（ユーザー指定）
class Keyword(Base):
    __tablename__ = "keywords"

    id      = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    keyword = Column(String, nullable=False)
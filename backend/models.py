from sqlalchemy import Column, Integer, String, Boolean, ForeignKey
from database import Base

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    google_id = Column(String, unique=True, index=True)
    email = Column(String)
    refresh_token = Column(String)  # 暗号化して保存


class Calendar(Base):
    __tablename__ = "calendars"

    id           = Column(Integer, primary_key=True)
    user_id      = Column(Integer, ForeignKey("users.id"), nullable=False)
    calendar_id  = Column(String, nullable=False)   # Google側のカレンダーID
    display_name = Column(String, nullable=False)
    is_active    = Column(Boolean, default=True, nullable=False)
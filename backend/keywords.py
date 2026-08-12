from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from database import get_db
from models import User, Keyword
from auth import get_current_user   # ← Day 3 と同じ import 元に調整

router = APIRouter(prefix="/api", tags=["keywords"])


class KeywordIn(BaseModel):
    keyword: str = Field(min_length=1, max_length=50)


class KeywordOut(BaseModel):
    id: int
    keyword: str
    model_config = {"from_attributes": True}


@router.get("/keywords", response_model=list[KeywordOut])
def list_keywords(user: User = Depends(get_current_user),
                  db: Session = Depends(get_db)):
    return db.query(Keyword).filter(Keyword.user_id == user.id).all()


@router.post("/keywords", response_model=KeywordOut, status_code=201)
def add_keyword(body: KeywordIn,
                user: User = Depends(get_current_user),
                db: Session = Depends(get_db)):
    word = body.keyword.strip()
    exists = db.query(Keyword).filter(
        Keyword.user_id == user.id, Keyword.keyword == word
    ).first()
    if exists:
        raise HTTPException(409, "already registered")

    kw = Keyword(user_id=user.id, keyword=word)
    db.add(kw)
    db.commit()
    db.refresh(kw)
    return kw


@router.delete("/keywords/{keyword_id}", status_code=204)
def delete_keyword(keyword_id: int,
                   user: User = Depends(get_current_user),
                   db: Session = Depends(get_db)):
    kw = db.query(Keyword).filter(
        Keyword.id == keyword_id, Keyword.user_id == user.id   # ← 所有者チェック
    ).first()
    if kw is None:
        raise HTTPException(404, "not found")
    db.delete(kw)
    db.commit()
"""요청 · 응답 본문의 모양 — 화면(onboarding-todo-web)과 약속한 API 계약.

DB 모델과 따로 두어, 테이블이 바뀌어도 약속한 JSON 모양은 지킬 수 있게 한다.
"""

import re
from datetime import date
from typing import Annotated, Literal

from pydantic import BaseModel, BeforeValidator, ConfigDict


def _only_yyyy_mm_dd(value: object) -> object:
    """Pydantic의 date는 숫자(timestamp)나 "2026-12-27T00:00:00"도 받아 주므로, 약속한 모양만 통과시킨다."""
    if not isinstance(value, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
        raise ValueError("날짜는 YYYY-MM-DD 모양이어야 합니다")
    return value


RequestDate = Annotated[date, BeforeValidator(_only_yyyy_mm_dd)]
Priority = Literal["low", "normal", "high"]  # 그 밖의 값은 422


class TodoCreate(BaseModel):
    title: str
    due_date: RequestDate | None = None
    priority: Priority = "normal"


class TodoUpdate(BaseModel):
    title: str | None = None
    completed: bool | None = None
    due_date: RequestDate | None = None
    priority: Priority | None = None


class TodoResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)  # Todo 객체의 속성을 읽어 이 모양으로 바꾼다

    id: int
    title: str
    completed: bool
    created_at: str
    due_date: date | None
    priority: Priority

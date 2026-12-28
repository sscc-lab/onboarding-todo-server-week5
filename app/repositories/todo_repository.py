"""Repository — DB에 닿는 유일한 곳. 규칙도 HTTP도 모른다."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.todo import Todo


class TodoRepository:
    def __init__(self, session: Session):
        self.session = session

    def find_all(self) -> list[Todo]:
        """전부 찾기 — 최신순."""
        return list(self.session.scalars(select(Todo).order_by(Todo.id.desc())))

    def find_by_id(self, todo_id: int) -> Todo | None:
        return self.session.get(Todo, todo_id)

    def save(self, todo: Todo) -> Todo:
        """새 Todo는 INSERT, 이미 있던 Todo는 UPDATE — DB가 정한 값(id)까지 받아 온다."""
        self.session.add(todo)
        self.session.commit()
        self.session.refresh(todo)
        return todo

    def delete(self, todo: Todo) -> None:
        self.session.delete(todo)
        self.session.commit()

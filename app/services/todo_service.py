"""Service — TODO의 규칙. HTTP를 모르므로 실패는 이 파일의 예외로 알린다."""

from datetime import date, datetime

from app.models.todo import Todo
from app.repositories.todo_repository import TodoRepository


class TodoNotFoundError(Exception):
    """그 id의 TODO가 없다."""


class InvalidTitleError(Exception):
    """제목이 비어 있다."""


class InvalidDueDateError(Exception):
    """마감일이 오늘보다 앞이다."""


def now() -> str:
    return datetime.now().isoformat(timespec="seconds")


class TodoService:
    def __init__(self, repository: TodoRepository):
        self.repository = repository

    def list_todos(self) -> list[Todo]:
        return self.repository.find_all()

    def create_todo(self, title: str, due_date: date | None = None, priority: str = "normal") -> Todo:
        todo = Todo(title=self._clean_title(title), completed=False, created_at=now(), priority=priority)
        if due_date is not None:
            todo.due_date = self._check_due_date(due_date)
        return self.repository.save(todo)

    def update_todo(
        self,
        todo_id: int,
        title: str | None = None,
        completed: bool | None = None,
        due_date: date | None = None,
        priority: str | None = None,
    ) -> Todo:
        """보낸 값만 바꾼다 — None은 "보내지 않았다"."""
        todo = self._get(todo_id)
        if title is not None:
            todo.title = self._clean_title(title)
        if completed is not None:
            todo.completed = completed
        if due_date is not None:
            todo.due_date = self._check_due_date(due_date)
        if priority is not None:
            todo.priority = priority
        return self.repository.save(todo)

    def delete_todo(self, todo_id: int) -> None:
        self.repository.delete(self._get(todo_id))

    def _get(self, todo_id: int) -> Todo:
        todo = self.repository.find_by_id(todo_id)
        if todo is None:
            raise TodoNotFoundError(todo_id)
        return todo

    @staticmethod
    def _clean_title(title: str) -> str:
        """규칙: 앞뒤 공백을 지우고, 남는 글자가 있어야 한다."""
        title = title.strip()
        if not title:
            raise InvalidTitleError()
        return title

    @staticmethod
    def _check_due_date(due_date: date) -> date:
        """규칙: 마감일은 오늘이거나 그 뒤여야 한다."""
        if due_date < date.today():
            raise InvalidDueDateError()
        return due_date

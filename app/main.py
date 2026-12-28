"""앱 조립 — 설정 · CORS · Router를 모아 FastAPI 앱을 만든다."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import init_db
from app.routers import todo

app = FastAPI(title="onboarding-todo-server")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_methods=["*"],
    allow_headers=["*"],
)

init_db()
app.include_router(todo.router)


@app.get("/")
def health():
    # 지금 어느 Commit이 돌고 있는지 — CD가 배포가 끝났는지 이것으로 확인한다
    return {"status": "ok", "version": settings.version}

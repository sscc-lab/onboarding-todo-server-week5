# AGENTS.md — onboarding-todo-server

이 저장소를 고칠 때 지키는 규칙. 규칙이 바뀌면 같은 PR에서 이 파일도 고친다.

## 프로젝트

- TODO 서비스의 Backend. Python 3.12 · FastAPI · SQLAlchemy 2 · Pydantic 2.
- 화면은 `onboarding-todo-web`에 있고, 두 저장소는 아래 "API 계약"으로만 이어진다.
- DB는 로컬 SQLite(`todo.db`), 배포 Supabase PostgreSQL. `DATABASE_URL`로 고른다.

## 구조와 Layer 책임

| 위치 | 하는 일 | 두지 않는 것 |
|---|---|---|
| `app/routers/` | 요청에서 값 꺼내기, Service 부르기, 예외 → 상태 코드 | 규칙 · SQL |
| `app/services/` | 규칙. 실패는 이 파일의 `…Error` 예외로 던진다 | `HTTPException` · 상태 코드 · `session` |
| `app/repositories/` | DB 접근 (`Session` · `select`) | HTTP · 규칙 |
| `app/models/` · `app/schemas/` | 테이블 모양 · 요청/응답 JSON 모양 | 동작 |
| `app/config.py` | 환경변수를 읽는 유일한 곳 | — |
| `app/main.py` | 조립 — CORS · Router 등록 · `GET /` | 기능 |

- 의존은 Router → Service → Repository 한 방향. 거꾸로 import하지 않는다.
- 새 기능은 아래층부터: models → schemas → repositories(조회가 바뀔 때만) → services → routers → tests.

## API 계약

- 경로는 `/todos` · `/todos/{id}`, 동작은 Method로 나타낸다. JSON 키는 snake_case, 날짜는 `YYYY-MM-DD`.
- 등록 201 · 삭제 204 · 규칙 위반 400 · 없는 id 404 · JSON 모양이 틀리면 422(FastAPI가 자동).
- PATCH는 보낸 값만 바꾼다.
- 계약이 바뀌면 PR 본문에 `onboarding-todo-web`(`js/api.js`와 테스트)에서 할 일을 적는다. 서버가 먼저 배포된다.

## DB 변경

`create_all`은 **없는 테이블만** 만든다. 모델에 열을 더해도 이미 있는 DB에는 생기지 않고, 테스트는 매번 새 DB라 이 문제를 잡지 못한다.

1. 새 열은 `nullable`이거나 `server_default`를 준다 — 이미 있는 행이 있다.
2. PR 본문에 PostgreSQL용 `ALTER TABLE` 문을 적는다.
3. Merge **전에** Supabase SQL Editor에서 실행한다. 빠뜨리면 배포 뒤 `column … does not exist`로 500이 난다.
4. 로컬 `todo.db`는 지우거나 같은 문을 실행한다.

## Git · PR

- Issue 하나 = Branch 하나 = PR 하나. `main`은 PR로만 바뀌고 Squash Merge한다.
- Branch `type/#번호-설명` · Commit `#번호 type: 내용` · PR 제목 `[#번호] 내용` · 본문에 `Closes #번호`.
- type은 feat · fix · docs · refactor · test · chore.

## 테스트 · 빌드 · 배포

```bash
pip install -r requirements-dev.txt
pytest                             # 전부 통과해야 PR을 연다
uvicorn app.main:app --reload      # http://localhost:8000/docs
docker build -t todo-server .
```

- 기능을 더하면 API 테스트(`client` fixture)를, 규칙을 더하면 Service 테스트(`FakeRepository`)도 더한다.
- PR에는 `test`와 `build`가 모두 초록이어야 한다. 배포는 Merge하면 `.github/workflows/ci-cd.yml`이 한다.

## 하지 말 것

- DB 주소 · 비밀번호 · Deploy Hook을 코드 · 로그 · PR에 쓰지 않는다.
- 요청하지 않은 정리 · 이름 바꾸기 · 포맷 변경을 섞지 않는다.
- 테스트를 지우거나 skip해서 통과시키지 않는다.

## 끝났다고 말하기 전에

- [ ] `pytest`가 전부 통과하고 새 기능의 테스트가 있다
- [ ] Service에 HTTP가, Router에 규칙 · SQL이 없다
- [ ] 열을 바꿨다면 `ALTER TABLE`을 PR 본문에 적었다
- [ ] 계약이 바뀌었다면 web에서 할 일을 PR 본문에 적었다

---
name: backend-feature
description: onboarding-todo-server의 TODO에 필드를 더하거나 API 기능을 더할 때 쓴다. "필드 추가", "API 추가", "[FEAT] TODO에 … 추가" Issue 구현 요청이 해당한다. 계약 표 → Layer 순서대로 수정 → 테스트 → DB 변경 확인 → PR 본문까지의 절차.
---

# Backend 기능 추가

2회차 CRUD와 4회차 마감일을 만들며 되풀이한 순서다. 규칙은 `AGENTS.md`에 있고, 여기에는 **순서와 확인**만 둔다.

## 0. 시작 전에 — 계약 표부터

**파일을 하나라도 고치기 전에** 아래 표를 채워 답으로 출력한다. Issue에 이미 표가 있어도 이 모양으로 다시 쓴다 — 빠진 칸을 찾는 것이 목적이다.
답이 없는 칸은 묻고, 물을 수 없으면 고른 답과 이유를 표에 적고 진행한다.

| 칸 | 채울 것 |
|---|---|
| 요청 | 어느 Method · 경로에 어떤 키가 더해지나 |
| 응답 | 무엇이 더해지나, 값이 없을 때는 무엇인가 |
| 거부 | 어떤 값이 400(규칙)이고 어떤 값이 422(모양)인가 |
| `null` | PATCH에 `null`을 보내면? 정하지 않았으면 "보내지 않았다"로 본다(다른 필드와 같다) |
| DB | 새 열의 이름 · 타입 · 비어도 되는가 |
| 범위 밖 | 이번에 하지 않는 것 |

## 1. 고치는 순서

1. `app/models/todo.py` — 열
2. `app/schemas/todo.py` — `TodoCreate` · `TodoUpdate` · `TodoResponse`에 같은 키. 정해진 값 몇 개뿐이면 `Literal`로 두어 422를 FastAPI에 맡긴다
3. `app/services/todo_service.py` — 규칙과 예외. `update_todo`에서 `None`은 "보내지 않았다"
4. `app/routers/todo.py` — 값 넘기기, 새 예외 → 상태 코드
5. `tests/`

## 2. 테스트

- 보내지 않았을 때: 기존 요청이 그대로 동작하고 응답 값이 계약과 같은가
- 보냈을 때: 응답과 `GET /todos` 둘 다에 보이는가
- 거부: 400과 422를 따로
- PATCH: 그 값만 바뀌고, 다른 값만 PATCH해도 그 값이 남아 있는가

`pytest`가 전부 통과할 때까지 끝났다고 말하지 않는다.

## 3. DB 변경 확인

- PostgreSQL용 `ALTER TABLE` 문을 만든다. 비울 수 없는 열이면 `NOT NULL DEFAULT …`까지 쓴다.
- **이미 행이 있는** 테이블에서 확인한다. 옛 모양의 로컬 `todo.db`에 서버를 띄워 `GET /todos`가 500인지 보고, 같은 문을 실행한 뒤 200인지 본다. 못 했으면 PR에 "확인하지 못함"이라고 적는다.
- 사용자에게 "Merge 전에 Supabase에서 실행해야 한다"고 알린다.

## 4. PR 본문

`Closes #번호` · 바꾼 것 · `ALTER TABLE` · `pytest` 결과 · web에서 할 일 · 사용한 Skill 이름과 Skill대로 안 된 곳

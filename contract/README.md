# API 계약

서버와 화면(`onboarding-todo-web`)이 약속한 내용입니다. 서버를 다른 Framework로 바꿔도 이 약속은 그대로여야 합니다.

## 테스트

서버를 먼저 띄우고 다른 터미널에서 실행합니다.

```bash
uvicorn app.main:app --port 8000                     # 터미널 1

pip install -r contract/requirements.txt             # 터미널 2
BASE_URL=http://localhost:8000 pytest -v contract/
```

Windows PowerShell에서는 이렇게 실행합니다.

```powershell
$env:BASE_URL="http://localhost:8000"; pytest -v contract/
```

| 파일 | 테스트 | 내용 |
|---|---|---|
| `test_contract.py` | 16개 | 목록, 등록, 수정, 삭제, 마감일, CORS |
| `test_contract_priority.py` | 3개 | 우선순위. 4회차 심화에서 만들지 않았다면 이 파일을 지우세요 |

`BASE_URL` 없이 `pytest`만 실행하면 계약 테스트는 건너뜁니다.

## 계약 표

1단계에서 직접 채웁니다. 테스트 코드와 http://localhost:8000/docs를 보고 적으세요.

| 요청 | 본문 | 성공 | 실패 |
|---|---|---|---|
| `GET /todos` | 없음 | 200, TODO 배열 (최신순) | |
| `POST /todos` | | | |
| `PATCH /todos/{id}` | | | |
| `DELETE /todos/{id}` | | | |

| 상태 코드 | 언제 | 오류 본문 |
|---|---|---|
| 400 | | |
| 404 | | |
| 422 | | |

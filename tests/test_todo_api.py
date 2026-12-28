"""API 계약 테스트 — 2회차 README의 API 계약을 그대로 시험한다.

구조를 바꿔도(리팩터링) 밖에서 보는 동작은 그대로여야 한다. 이 테스트가 그 약속을 지킨다.
화면(onboarding-todo-web)은 이 계약만 믿고 API를 부른다.
"""

from datetime import date, timedelta

import pytest


def create(client, title):
    return client.post("/todos", json={"title": title})


def test_health(client):
    r = client.get("/")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_list_is_empty_at_first(client):
    assert client.get("/todos").json() == []


def test_create_strips_title(client):
    r = create(client, "  공부하기 ")
    assert r.status_code == 201
    body = r.json()
    assert body["title"] == "공부하기"
    assert body["completed"] is False
    assert isinstance(body["id"], int)


def test_create_blank_title_is_400(client):
    assert create(client, "   ").status_code == 400


def test_list_is_newest_first(client):
    create(client, "첫째")
    create(client, "둘째")
    assert [t["title"] for t in client.get("/todos").json()] == ["둘째", "첫째"]


def test_update_title(client):
    todo_id = create(client, "공부하기").json()["id"]
    r = client.patch(f"/todos/{todo_id}", json={"title": "복습하기"})
    assert r.status_code == 200
    assert r.json()["title"] == "복습하기"


def test_update_completed_keeps_title(client):
    todo_id = create(client, "공부하기").json()["id"]
    r = client.patch(f"/todos/{todo_id}", json={"completed": True})
    assert r.status_code == 200
    assert r.json()["completed"] is True
    assert r.json()["title"] == "공부하기"
    saved = [t for t in client.get("/todos").json() if t["id"] == todo_id]
    assert saved[0]["completed"] is True  # 다시 조회해도 저장되어 있다 (commit)


def test_update_missing_is_404(client):
    assert client.patch("/todos/99999", json={"completed": True}).status_code == 404


def test_delete(client):
    todo_id = create(client, "공부하기").json()["id"]
    assert client.delete(f"/todos/{todo_id}").status_code == 204
    assert todo_id not in [t["id"] for t in client.get("/todos").json()]


def test_delete_missing_is_404(client):
    assert client.delete("/todos/99999").status_code == 404


def test_create_with_due_date(client):
    today = date.today().isoformat()
    r = client.post("/todos", json={"title": "공부하기", "due_date": today})  # 오늘도 된다
    assert r.status_code == 201
    assert r.json()["due_date"] == today
    assert client.get("/todos").json()[0]["due_date"] == today


def test_due_date_is_null_when_not_sent(client):
    assert create(client, "공부하기").json()["due_date"] is None
    assert client.get("/todos").json()[0]["due_date"] is None


def test_create_past_due_date_is_400(client):
    yesterday = (date.today() - timedelta(days=1)).isoformat()
    assert client.post("/todos", json={"title": "공부하기", "due_date": yesterday}).status_code == 400
    assert client.get("/todos").json() == []


# 뒤의 셋은 Pydantic의 date가 그냥 받아 주는 값 — 계약은 YYYY-MM-DD뿐이다
@pytest.mark.parametrize(
    "due_date", ["내일", "", "2099/01/01", "2099-1-1", "2099-02-30", "2099-01-01T00:00:00", "4070908800", 4070908800]
)
def test_wrong_due_date_shape_is_422(client, due_date):
    todo_id = create(client, "공부하기").json()["id"]
    assert client.post("/todos", json={"title": "복습하기", "due_date": due_date}).status_code == 422
    assert client.patch(f"/todos/{todo_id}", json={"due_date": due_date}).status_code == 422


def test_update_due_date_keeps_the_rest(client):
    todo_id = create(client, "공부하기").json()["id"]
    tomorrow = (date.today() + timedelta(days=1)).isoformat()
    r = client.patch(f"/todos/{todo_id}", json={"due_date": tomorrow})
    assert r.status_code == 200
    assert r.json()["due_date"] == tomorrow
    assert r.json()["title"] == "공부하기"
    r = client.patch(f"/todos/{todo_id}", json={"completed": True})
    assert r.json()["due_date"] == tomorrow  # 보내지 않은 마감일은 그대로


def test_update_past_due_date_is_400_and_changes_nothing(client):
    todo_id = create(client, "공부하기").json()["id"]
    yesterday = (date.today() - timedelta(days=1)).isoformat()
    r = client.patch(f"/todos/{todo_id}", json={"title": "복습하기", "due_date": yesterday})
    assert r.status_code == 400
    saved = client.get("/todos").json()[0]
    assert saved["title"] == "공부하기"
    assert saved["due_date"] is None


def test_update_due_date_missing_is_404(client):
    r = client.patch("/todos/99999", json={"due_date": date.today().isoformat()})
    assert r.status_code == 404


@pytest.mark.parametrize("priority", ["low", "normal", "high"])
def test_create_with_priority(client, priority):
    r = client.post("/todos", json={"title": "공부하기", "priority": priority})
    assert r.status_code == 201
    assert r.json()["priority"] == priority
    assert client.get("/todos").json()[0]["priority"] == priority


def test_priority_is_normal_when_not_sent(client):
    assert create(client, "공부하기").json()["priority"] == "normal"
    assert client.get("/todos").json()[0]["priority"] == "normal"


@pytest.mark.parametrize("priority", ["urgent", "", "HIGH", " high", 1])
def test_wrong_priority_is_422(client, priority):
    todo_id = create(client, "공부하기").json()["id"]
    assert client.post("/todos", json={"title": "복습하기", "priority": priority}).status_code == 422
    assert client.patch(f"/todos/{todo_id}", json={"priority": priority}).status_code == 422
    saved = client.get("/todos").json()
    assert [(t["title"], t["priority"]) for t in saved] == [("공부하기", "normal")]


def test_update_priority_keeps_the_rest(client):
    today = date.today().isoformat()
    todo_id = client.post("/todos", json={"title": "공부하기", "due_date": today}).json()["id"]
    r = client.patch(f"/todos/{todo_id}", json={"priority": "high"})
    assert r.status_code == 200
    assert r.json()["priority"] == "high"
    assert r.json()["title"] == "공부하기"
    assert r.json()["completed"] is False
    assert r.json()["due_date"] == today
    r = client.patch(f"/todos/{todo_id}", json={"completed": True})
    assert r.json()["priority"] == "high"  # 보내지 않은 우선순위는 그대로
    assert client.get("/todos").json()[0]["priority"] == "high"


def test_update_priority_missing_is_404(client):
    assert client.patch("/todos/99999", json={"priority": "high"}).status_code == 404


def test_cors_allows_local_web(client):
    r = client.get("/todos", headers={"Origin": "http://localhost:5500"})
    assert r.headers.get("access-control-allow-origin") == "http://localhost:5500"

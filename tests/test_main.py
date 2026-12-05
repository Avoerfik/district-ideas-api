from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_get_ideas():
    response = client.get("/ideas")
    assert response.status_code == 200
    assert isinstance(response.json(), list)
    assert len(response.json()) >= 2


def test_create_idea_success():
    payload = {
        "title": "Площадка для выгула собак",
        "description": "Огородить пустырь за школой и поставить урны.",
        "category": "Благоустройство",
        "author": "Иван",
    }
    response = client.post("/ideas", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == payload["title"]
    assert data["votes"] == 0
    assert data["status"] == "Новая"
    assert "id" in data


def test_create_idea_validation_error():
    # Слишком короткий заголовок и отсутствие обязательных полей
    response = client.post("/ideas", json={"title": "А"})
    assert response.status_code == 422


def test_vote_for_idea():
    # Создаём идею
    create_resp = client.post(
        "/ideas",
        json={
            "title": "Починить скамейки",
            "description": "Заменить сломанные доски в сквере.",
            "category": "Благоустройство",
            "author": "Ольга",
        },
    )
    idea_id = create_resp.json()["id"]

    # Голосуем дважды
    vote1 = client.post(f"/ideas/{idea_id}/vote")
    assert vote1.status_code == 200
    assert vote1.json()["votes"] == 1

    vote2 = client.post(f"/ideas/{idea_id}/vote")
    assert vote2.json()["votes"] == 2


def test_update_status():
    create_resp = client.post(
        "/ideas",
        json={
            "title": "Новый пешеходный переход",
            "description": "Нанести зебру возле поликлиники.",
            "category": "Транспорт",
            "author": "Дмитрий",
        },
    )
    idea_id = create_resp.json()["id"]

    patch_resp = client.patch(f"/ideas/{idea_id}/status", json={"status": "Реализована"})
    assert patch_resp.status_code == 200
    assert patch_resp.json()["status"] == "Реализована"


def test_not_found_errors():
    assert client.post("/ideas/99999/vote").status_code == 404
    assert client.patch("/ideas/99999/status", json={"status": "Одобрена"}).status_code == 404


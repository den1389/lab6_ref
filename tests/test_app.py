import pytest
from unittest.mock import MagicMock, patch


@pytest.fixture
def client():
    mock_collection = MagicMock()
    with patch("app.main.collection", mock_collection):
        from app.main import app
        app.config["TESTING"] = True
        with app.test_client() as c:
            yield c, mock_collection


def test_index(client):
    c, _ = client
    response = c.get("/")
    assert response.status_code == 200
    data = response.get_json()
    assert data["status"] == "ok"


def test_get_items_empty(client):
    c, mock_col = client
    mock_col.find.return_value = []
    response = c.get("/items")
    assert response.status_code == 200
    assert response.get_json() == []


def test_get_items_with_data(client):
    c, mock_col = client
    mock_col.find.return_value = [
        {"name": "item1", "value": 10},
        {"name": "item2", "value": 20},
    ]
    response = c.get("/items")
    assert response.status_code == 200
    data = response.get_json()
    assert len(data) == 2
    assert data[0]["name"] == "item1"


def test_create_item_success(client):
    c, mock_col = client
    mock_col.insert_one.return_value = MagicMock()
    response = c.post("/items", json={"name": "test_item", "value": 42})
    assert response.status_code == 201
    data = response.get_json()
    assert data["message"] == "Item created"
    assert data["item"]["name"] == "test_item"


def test_create_item_missing_name(client):
    c, _ = client
    response = c.post("/items", json={"value": 42})
    assert response.status_code == 400
    data = response.get_json()
    assert "error" in data


def test_create_item_no_body(client):
    c, _ = client
    response = c.post("/items", json={})
    assert response.status_code == 400


def test_delete_item_not_found(client):
    c, mock_col = client
    mock_col.delete_one.return_value = MagicMock(deleted_count=0)
    response = c.delete("/items/nonexistent")
    assert response.status_code == 404


def test_delete_item_success(client):
    c, mock_col = client
    mock_col.delete_one.return_value = MagicMock(deleted_count=1)
    response = c.delete("/items/test_item")
    assert response.status_code == 200
    data = response.get_json()
    assert "deleted" in data["message"]

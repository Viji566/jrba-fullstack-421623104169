import pytest
from app import app, init_db


@pytest.fixture
def client(tmp_path):
    app.config["TESTING"] = True
    app.config["SECRET_KEY"] = "test-secret"
    app.config["DATABASE"] = str(tmp_path / "test_app.db")

    with app.app_context():
        init_db()

    with app.test_client() as client:
        yield client


def test_home_page(client):
    response = client.get("/")
    assert response.status_code == 200


def test_health_api(client):
    response = client.get("/api/health")
    assert response.status_code == 200


def test_courts_api(client):
    response = client.get("/api/courts")
    assert response.status_code == 200


def test_register_requires_json(client):
    response = client.post("/api/register")
    assert response.status_code == 415


def test_login_requires_json(client):
    response = client.post("/api/login")
    assert response.status_code == 415


def test_bookings_require_login(client):
    response = client.get("/api/bookings")
    assert response.status_code == 401
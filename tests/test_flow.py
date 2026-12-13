import os
import uuid
import pytest
import app as arena


@pytest.fixture
def client(tmp_path):
    arena.app.config["TESTING"] = True
    arena.app.config["DATABASE"] = str(tmp_path / "test_flow.db")

    with arena.app.app_context():
        arena.init_db()

    with arena.app.test_client() as client:
        yield client


def register_user(client, name, email):
    return client.post("/api/register", json={
        "name": name,
        "email": email,
        "password": "Password123"
    })


def login_user(client, email):
    return client.post("/api/login", json={
        "email": email,
        "password": "Password123"
    })


def test_complete_customer_booking_flow(client):
    email = f"customer_{uuid.uuid4().hex[:8]}@example.com"

    # Register
    response = register_user(client, "Test Customer", email)
    assert response.status_code == 201

    # Login
    response = login_user(client, email)
    assert response.status_code == 200

    # Check profile
    response = client.get("/api/me")
    assert response.status_code == 200

    # Check available slots
    response = client.get(
        "/api/courts/1/slots?date=2026-12-20"
    )
    assert response.status_code == 200

    # Book a court
    response = client.post("/api/bookings", json={
        "court_id": 1,
        "play_date": "2026-12-20",
        "start_hour": 10,
        "hours": 2
    })
    assert response.status_code == 201

    booking_id = response.get_json()["booking_id"]
    assert response.get_json()["amount"] == 2596

    # Check that the slot is unavailable
    response = client.get(
        "/api/courts/1/slots?date=2026-12-20"
    )
    assert response.status_code == 200

    # Check personal bookings
    response = client.get("/api/bookings")
    assert response.status_code == 200

    # Cancel booking
    response = client.post(
        f"/api/bookings/{booking_id}/cancel"
    )
    assert response.status_code == 200

    # Check cancellation
    response = client.get("/api/bookings")
    assert response.status_code == 200

    # Logout
    response = client.post("/api/logout")
    assert response.status_code == 200

    # Check protected route after logout
    response = client.get("/api/bookings")
    assert response.status_code == 401


def test_customer_cannot_cancel_another_customers_booking(client):
    email1 = f"owner_{uuid.uuid4().hex[:8]}@example.com"
    email2 = f"other_{uuid.uuid4().hex[:8]}@example.com"

    # First customer registers and books
    assert register_user(client, "Customer One", email1).status_code == 201
    assert login_user(client, email1).status_code == 200

    response = client.post("/api/bookings", json={
        "court_id": 2,
        "play_date": "2026-12-21",
        "start_hour": 10,
        "hours": 1
    })
    assert response.status_code == 201

    booking_id = response.get_json()["booking_id"]

    # Logout first customer
    client.post("/api/logout")

    # Second customer registers and logs in
    assert register_user(client, "Customer Two", email2).status_code == 201
    assert login_user(client, email2).status_code == 200

    # Second customer tries to cancel first customer's booking
    response = client.post(
        f"/api/bookings/{booking_id}/cancel"
    )
    assert response.status_code == 404

def test_register_and_login_applicant(client):
    # 1. Register applicant
    res = client.post(
        "/auth/register",
        json={
            "full_name": "Test Applicant",
            "email": "applicant@test.com",
            "password": "Password123",
            "role": "applicant",
        },
    )
    assert res.status_code == 201
    data = res.json()
    assert data["email"] == "applicant@test.com"
    assert "hashed_password" not in data

    # 2. Login and obtain JWT token
    login_res = client.post(
        "/auth/login",
        data={"username": "applicant@test.com", "password": "Password123"},
    )
    assert login_res.status_code == 200
    token = login_res.json()["access_token"]

    # 3. Access protected /auth/me endpoint
    me_res = client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me_res.status_code == 200
    assert me_res.json()["role"] == "applicant"


def test_duplicate_email_rejected(client):
    payload = {
        "full_name": "User One",
        "email": "dup@test.com",
        "password": "Password123",
        "role": "applicant",
    }
    assert client.post("/auth/register", json=payload).status_code == 201
    dup_res = client.post("/auth/register", json=payload)
    assert dup_res.status_code == 400


def test_public_admin_registration_blocked(client):
    res = client.post(
        "/auth/register",
        json={
            "full_name": "Hacker",
            "email": "admin@test.com",
            "password": "Password123",
            "role": "admin",
        },
    )
    assert res.status_code == 403
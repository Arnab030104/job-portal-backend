def get_auth_headers(client, email: str, password: str, role: str, name: str = "Test User"):
    client.post(
        "/auth/register",
        json={"full_name": name, "email": email, "password": password, "role": role},
    )
    res = client.post("/auth/login", data={"username": email, "password": password})
    token = res.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_full_job_and_application_flow(client):
    employer_headers = get_auth_headers(client, "hr@corp.com", "Password123", "employer", "HR Manager")
    applicant_headers = get_auth_headers(client, "dev@user.com", "Password123", "applicant", "Dev Candidate")

    # 1. Applicant cannot create a job (403 Forbidden)
    forbidden_job = client.post(
        "/jobs/",
        json={
            "title": "Backend Engineer",
            "description": "Build FastAPI microservices.",
            "company_name": "Corp",
            "location": "Bengaluru",
        },
        headers=applicant_headers,
    )
    assert forbidden_job.status_code == 403

    # 2. Employer creates a job (201 Created)
    job_res = client.post(
        "/jobs/",
        json={
            "title": "Python Backend Developer",
            "description": "Build REST APIs with FastAPI and PostgreSQL.",
            "company_name": "TechCorp",
            "location": "Bengaluru",
            "salary_min": 600000,
            "salary_max": 1000000,
        },
        headers=employer_headers,
    )
    assert job_res.status_code == 201
    job_id = job_res.json()["id"]

    # 3. Applicant searches for the job
    search_res = client.get("/jobs/?search=python&min_salary=700000")
    assert search_res.status_code == 200
    assert search_res.json()["total"] == 1

    # 4. Applicant applies for the job (201 Created)
    apply_res = client.post(
        f"/applications/{job_id}",
        json={"cover_letter": "Strong Python & SQL background."},
        headers=applicant_headers,
    )
    assert apply_res.status_code == 201
    application_id = apply_res.json()["id"]

    # 5. Duplicate application is blocked (400 Bad Request)
    dup_apply = client.post(f"/applications/{job_id}", json={}, headers=applicant_headers)
    assert dup_apply.status_code == 400

    # 6. Employer shortlists the candidate
    status_res = client.patch(
        f"/applications/{application_id}/status",
        json={"status": "shortlisted"},
        headers=employer_headers,
    )
    assert status_res.status_code == 200
    assert status_res.json()["status"] == "shortlisted"
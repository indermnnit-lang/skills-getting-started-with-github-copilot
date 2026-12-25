import pytest


def test_root_redirects_to_activity_page(client):
    response = client.get("/", follow_redirects=False)

    assert response.status_code == 307
    assert response.headers["location"] == "/static/index.html"


def test_get_activities_returns_activity_details(client):
    response = client.get("/activities")

    assert response.status_code == 200
    assert response.json() == {
        "Chess Club": {
            "description": "Play chess",
            "schedule": "Fridays",
            "max_participants": 12,
            "participants": ["existing@mergington.edu"],
        }
    }


def test_signup_and_unregister_update_activities(client):
    email = "new+student@mergington.edu"
    url = "/activities/Chess%20Club/signup"

    response = client.post(url, params={"email": email})
    assert response.status_code == 200
    assert response.json() == {"message": f"Signed up {email} for Chess Club"}
    assert client.get("/activities").json()["Chess Club"]["participants"] == [
        "existing@mergington.edu",
        email,
    ]

    response = client.delete(url, params={"email": email})
    assert response.status_code == 200
    assert response.json() == {"message": f"Unregistered {email} from Chess Club"}
    assert client.get("/activities").json()["Chess Club"]["participants"] == [
        "existing@mergington.edu"
    ]


@pytest.mark.parametrize(
    ("method", "activity", "email", "status", "detail"),
    [
        ("post", "Chess Club", "existing@mergington.edu", 400,
         "Student already signed up for this activity"),
        ("post", "Unknown Club", "new@mergington.edu", 404,
         "Activity not found"),
        ("delete", "Chess Club", "missing@mergington.edu", 404,
         "Student is not signed up for this activity"),
        ("delete", "Unknown Club", "existing@mergington.edu", 404,
         "Activity not found"),
    ],
)
def test_registration_errors_leave_participants_unchanged(
    client, method, activity, email, status, detail
):
    response = client.request(
        method, f"/activities/{activity}/signup", params={"email": email}
    )

    assert response.status_code == status
    assert response.json()["detail"] == detail
    assert client.get("/activities").json()["Chess Club"]["participants"] == [
        "existing@mergington.edu"
    ]


@pytest.mark.parametrize("method", ["post", "delete"])
def test_signup_endpoints_require_email(client, method):
    response = client.request(method, "/activities/Chess%20Club/signup")

    assert response.status_code == 422
    assert client.get("/activities").json()["Chess Club"]["participants"] == [
        "existing@mergington.edu"
    ]

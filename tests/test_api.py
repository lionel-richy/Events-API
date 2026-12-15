from urllib.request import urlopen, Request
from urllib.error import HTTPError
import os
import pytest
from uuid import uuid4
import json



BASE_URL = os.environ.get("BASE_URL", "http://localhost:5000")


def test_health_endpoint_returns_200():
    with urlopen(f"{BASE_URL}/api/health", timeout=5) as response:
        assert response.status == 200
        body=json.load(response)
        assert body['status'] == 'healthy'



def test_register_creates_user():
    username = f"test_{uuid4().hex}"
    payload = {
        "username": username,
        "password": "password"
    }
    request = Request(f"{BASE_URL}/api/auth/register", method="POST", data=json.dumps(payload).encode('utf-8'), headers={'Content-Type': 'application/json'}),
    with urlopen(request[0], timeout=5) as response:
        assert response.status == 201
        body=json.load(response)
        assert body['user']['username'] == username


def get_access_token():
    credentials = {
        "username": f"test_{uuid4().hex}",
        "password": "password",
    }
    data = json.dumps(credentials).encode('utf-8')
    headers = {'Content-Type': 'application/json'}
    # Register the user first

    register_request = Request(f"{BASE_URL}/api/auth/register", method="POST", data=data, headers=headers)
    with urlopen(register_request, timeout=5) as register_response:
        assert register_response.status == 201

    # Now login with the same credentials

    login_request = Request(f"{BASE_URL}/api/auth/login", method="POST", data=data, headers=headers)
    with urlopen(login_request, timeout=5) as login_response:
        assert login_response.status == 200
        body=json.load(login_response)
        assert body['access_token']
        return body['access_token']



def test_login_returns_access_token():
    assert get_access_token()

def create_event(is_public=True):
    token = get_access_token()
    event = {
        "title": "Atelier Python",
        "date": "2030-06-15T10:00:00",
        "is_public": is_public
    }

    request = Request(f"{BASE_URL}/api/events", method="POST", data=json.dumps(event).encode('utf-8'), headers={'Content-Type': 'application/json', 'Authorization': f'Bearer {token}'})
    with urlopen(request, timeout=5) as response:
        assert response.status == 201
        body=json.load(response)
        assert body['title'] == event['title']
        assert body['date'] == event['date']
        assert body['is_public'] is is_public
        return body

def test_create_event_with_token():
    assert create_event()["id"] > 0

def test_rsvp_to_public_event_without_token():
    event_id = create_event()["id"]
    request = Request(
        f"{BASE_URL}/api/rsvps/event/{event_id}",
        data=json.dumps({"attending": True}).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    with urlopen(request, timeout=5) as response:
        assert response.status == 201
        body = json.load(response)
        assert body["event_id"] == event_id
        assert body["attending"] is True
        assert body["user_id"] is None

def test_duplicate_registration_returns_400():
    credentials = {
        "username": f"test_{uuid4().hex}",
        "password": "password",
    }
    request = Request(f"{BASE_URL}/api/auth/register", method="POST", data=json.dumps(credentials).encode('utf-8'), headers={'Content-Type': 'application/json'})
    with urlopen(request, timeout=5) as response:
        assert response.status == 201

    with pytest.raises(HTTPError) as error:
        urlopen(request, timeout=5)

    assert error.value.code == 400


def test_create_event_without_token_returns_401():
    event = {
        "title": "Atelier Python",
        "date": "2030-06-15T10:00:00"
    }
    request = Request(f"{BASE_URL}/api/events", method="POST", data=json.dumps(event).encode('utf-8'), headers={'Content-Type': 'application/json'})
    
    with pytest.raises(HTTPError) as error:
        urlopen(request, timeout=5)

    assert error.value.code == 401

def test_rsvp_to_private_event_without_token_returns_401():
    event_id = create_event(is_public=False)["id"]
    request = Request(
        f"{BASE_URL}/api/rsvps/event/{event_id}",
        data=json.dumps({"attending": True}).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    with pytest.raises(HTTPError) as error:
        urlopen(request, timeout=5)

    assert error.value.code == 401
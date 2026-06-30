import tempfile
from contextlib import closing
from pathlib import Path

import pytest

import app as contact_app


@pytest.fixture()
def client(monkeypatch):
    temp_dir = tempfile.TemporaryDirectory()
    monkeypatch.setattr(contact_app, "DATABASE", Path(temp_dir.name) / "test.db")
    contact_app.create_table()
    contact_app.app.config.update(TESTING=True, SECRET_KEY="test")
    with contact_app.app.test_client() as client:
        yield client
    temp_dir.cleanup()


def test_empty_contact_book(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"Your contact book is empty" in response.data


def test_contact_crud_flow(client):
    response = client.post(
        "/contact/add",
        data={
            "name": "Ananya Rao",
            "phone": "9876543210",
            "email": "ananya@example.com",
            "address": "Hyderabad",
            "notes": "College friend",
        },
        follow_redirects=True,
    )
    assert b"Ananya Rao" in response.data

    with closing(contact_app.get_db()) as database:
        contact_id = database.execute("SELECT id FROM contacts").fetchone()["id"]

    response = client.post(
        f"/contact/{contact_id}/edit",
        data={
            "name": "Ananya R.",
            "phone": "9999999999",
            "email": "ananya@example.com",
            "address": "Hyderabad",
            "notes": "Updated",
        },
        follow_redirects=True,
    )
    assert b"Ananya R." in response.data

    response = client.get("/?q=9999999999")
    assert b"Ananya R." in response.data

    response = client.post(f"/contact/{contact_id}/delete", follow_redirects=True)
    assert b"Your contact book is empty" in response.data


def test_required_fields(client):
    response = client.post(
        "/contact/add",
        data={"name": "", "phone": "", "email": "", "address": "", "notes": ""},
    )
    assert b"Name is required" in response.data

from unittest.mock import Mock
from app import main

def test_health_endpoint(client):

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}



def test_upload_rejects_invalid_file_type(client):
    response = client.post(
        "/upload",
        files={"file": ("notes.docx", b"some content")}
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Only PDF and TXT files are allowed."


def test_upload_rejects_empty_file(client):
    response = client.post(
        "/upload",
        files={"file": ("notes.txt", b"")}
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "The uploaded file is empty."


def test_upload_rejects_file_larger_than_10mb(client):
    large_content = b"a" * (10 * 1024 * 1024 + 1)

    response = client.post(
        "/upload",
        files={"file": ("large.txt", large_content)}
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "File size must be 10 MB or less."


def test_upload_successfully_indexes_txt_file(client, monkeypatch):
    create_document_mock = Mock()
    index_document_mock = Mock()

    monkeypatch.setattr(main, "create_document", create_document_mock)
    monkeypatch.setattr(main, "index_document", index_document_mock)

    response = client.post(
        "/upload",
        files={"file": ("notes.txt", b"This is test content.")}
    )

    assert response.status_code == 200
    assert response.json()["status"] == "success"
    assert response.json()["filename"] == "notes.txt"

    create_document_mock.assert_called_once()
    index_document_mock.assert_called_once()


def test_upload_accepts_uppercase_txt_extension(client, monkeypatch):
    monkeypatch.setattr(main, "create_document", Mock())
    monkeypatch.setattr(main, "index_document", Mock())

    response = client.post(
        "/upload",
        files={"file": ("notes.TXT", b"This is test content.")}
    )

    assert response.status_code == 200
    assert response.json()["status"] == "success"


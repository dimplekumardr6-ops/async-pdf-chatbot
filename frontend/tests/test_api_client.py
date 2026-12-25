from contextlib import contextmanager
from io import BytesIO

import httpx

from frontend.api.auth_api import login_user
from frontend.api.chat_api import chat_with_document
from frontend.api.client import APIClient
from frontend.api.document_api import upload_document


def test_login_uses_backend_form_contract(monkeypatch):
    calls = []

    def fake_request(method, url, **kwargs):
        calls.append((method, url, kwargs))
        return httpx.Response(
            200,
            json={
                "access_token": "access",
                "refresh_token": "refresh",
                "token_type": "bearer",
            },
        )

    monkeypatch.setattr(httpx, "request", fake_request)
    result = login_user(APIClient("http://backend", {}), "user@example.com", "Pass@123")

    assert result["token_type"] == "bearer"
    assert calls[0][0:2] == ("POST", "http://backend/auth/login")
    assert calls[0][2]["data"] == {
        "username": "user@example.com",
        "password": "Pass@123",
    }


def test_protected_request_refreshes_once_and_retries(monkeypatch):
    state = {
        "authenticated": True,
        "access_token": "expired",
        "refresh_token": "refresh-old",
    }
    calls = []

    def fake_request(method, url, **kwargs):
        calls.append(kwargs["headers"]["Authorization"])
        if len(calls) == 1:
            return httpx.Response(401, json={"detail": "expired"})
        return httpx.Response(200, json={"ok": True})

    def fake_refresh(url, **kwargs):
        assert url == "http://backend/auth/refresh"
        assert kwargs["json"] == {"refresh_token": "refresh-old"}
        return httpx.Response(
            200,
            json={
                "access_token": "access-new",
                "refresh_token": "refresh-new",
                "token_type": "bearer",
            },
        )

    monkeypatch.setattr(httpx, "request", fake_request)
    monkeypatch.setattr(httpx, "post", fake_refresh)

    response = APIClient("http://backend", state).request(
        "GET",
        "/documents/",
        authenticated=True,
    )

    assert response.json() == {"ok": True}
    assert calls == ["Bearer expired", "Bearer access-new"]
    assert state["refresh_token"] == "refresh-new"


def test_upload_uses_file_multipart_field(monkeypatch):
    captured = {}

    def fake_request(method, url, **kwargs):
        captured.update(method=method, url=url, kwargs=kwargs)
        return httpx.Response(200, json={"document_id": 7, "status": "pending"})

    monkeypatch.setattr(httpx, "request", fake_request)
    uploaded = BytesIO(b"document data")
    uploaded.name = "notes.txt"
    uploaded.type = "text/plain"

    result = upload_document(
        APIClient("http://backend", {"access_token": "access"}),
        uploaded,
    )

    assert result["status"] == "pending"
    assert captured["kwargs"]["files"]["file"][0] == "notes.txt"
    assert captured["kwargs"]["headers"]["Authorization"] == "Bearer access"


def test_chat_stream_sends_thread_and_captures_response_header(monkeypatch):
    captured = {}

    class FakeResponse:
        status_code = 200
        is_error = False
        headers = {"X-Thread-ID": "server-thread"}

        def __enter__(self):
            return self

        def __exit__(self, *_args):
            return False

        def iter_text(self):
            yield "first "
            yield "answer"

    @contextmanager
    def fake_stream(method, url, **kwargs):
        captured.update(method=method, url=url, kwargs=kwargs)
        yield FakeResponse()

    monkeypatch.setattr(httpx, "stream", fake_stream)
    thread_ids = []
    chunks = list(
        chat_with_document(
            APIClient("http://backend", {"access_token": "access"}),
            document_id=12,
            question="What is this?",
            thread_id=None,
            on_thread_id=thread_ids.append,
        )
    )

    assert "".join(chunks) == "first answer"
    assert thread_ids == ["server-thread"]
    assert captured["url"] == "http://backend/chat/"
    assert captured["kwargs"]["json"] == {
        "question": "What is this?",
        "document_id": 12,
        "thread_id": None,
    }


def test_chat_stream_refreshes_access_token_before_retry(monkeypatch):
    state = {
        "authenticated": True,
        "access_token": "expired",
        "refresh_token": "refresh-old",
    }
    authorization_headers = []
    attempts = 0

    class FakeResponse:
        is_error = False

        def __init__(self, status_code, headers=None):
            self.status_code = status_code
            self.headers = headers or {}

        def __enter__(self):
            return self

        def __exit__(self, *_args):
            return False

        def iter_text(self):
            yield "answer"

    @contextmanager
    def fake_stream(_method, _url, **kwargs):
        nonlocal attempts
        attempts += 1
        authorization_headers.append(kwargs["headers"]["Authorization"])
        if attempts == 1:
            yield FakeResponse(401)
        else:
            yield FakeResponse(200, {"X-Thread-ID": "server-thread"})

    def fake_refresh(_url, **_kwargs):
        return httpx.Response(
            200,
            json={
                "access_token": "access-new",
                "refresh_token": "refresh-new",
                "token_type": "bearer",
            },
        )

    monkeypatch.setattr(httpx, "stream", fake_stream)
    monkeypatch.setattr(httpx, "post", fake_refresh)
    thread_ids = []

    chunks = list(
        APIClient("http://backend", state).stream(
            "/chat/",
            {"question": "Question", "document_id": 3, "thread_id": None},
            on_thread_id=thread_ids.append,
        )
    )

    assert chunks == ["answer"]
    assert authorization_headers == ["Bearer expired", "Bearer access-new"]
    assert thread_ids == ["server-thread"]

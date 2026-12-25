from pathlib import Path

import httpx
from streamlit.testing.v1 import AppTest


def test_authenticated_dashboard_loads_backend_documents(monkeypatch):
    calls = []

    def fake_request(method, url, **kwargs):
        calls.append((method, url, kwargs))
        return httpx.Response(
            200,
            json={
                "message": "Documents retrieved successfully",
                "documents": [
                    {
                        "document_id": 4,
                        "filename": "guide.pdf",
                        "status": "completed",
                        "created_at": "2026-12-24T10:00:00",
                    }
                ],
            },
        )

    monkeypatch.setattr(httpx, "request", fake_request)
    app_file = Path(__file__).resolve().parents[1] / "app.py"
    app = AppTest.from_file(str(app_file))
    app.session_state["authenticated"] = True
    app.session_state["access_token"] = "access"
    app.session_state["refresh_token"] = "refresh"
    app.run()

    assert not app.exception
    assert calls[0][0] == "GET"
    assert calls[0][1].endswith("/documents/")
    assert calls[0][2]["headers"]["Authorization"] == "Bearer access"
    assert any(item.value == "Welcome to DocuChat" for item in app.title)

from typing import Any

from api.client import APIClient


def upload_document(client: APIClient, uploaded_file: Any) -> dict[str, Any]:
    uploaded_file.seek(0)
    return client.json(
        "POST",
        "/documents/upload",
        authenticated=True,
        files={
            "file": (
                uploaded_file.name,
                uploaded_file,
                uploaded_file.type or "application/octet-stream",
            )
        },
        timeout=120,
    )


def get_my_documents(client: APIClient) -> dict[str, Any]:
    return client.json("GET", "/documents/", authenticated=True, timeout=30)


def delete_document(client: APIClient, document_id: int) -> dict[str, Any]:
    return client.json(
        "DELETE",
        f"/documents/{document_id}",
        authenticated=True,
        timeout=30,
    )

import pytest
from app.models.user import User
from app.models.document import Document

# TEST 1: Successfully delete document
@pytest.mark.asyncio
async def test_delete_document_success(
    authenticated_client,
    db_session,
    tmp_path,
    monkeypatch
):
    client, user = authenticated_client

    # Create temporary PDF file
    file_path = tmp_path / "sample.pdf"
    file_path.write_bytes(b"Sample PDF content")

    # Create document record
    document = Document(
        user_id=user.id,
        filename="sample.pdf",
        file_path=str(file_path),
        status="completed"
    )

    db_session.add(document)
    await db_session.commit()
    await db_session.refresh(document)

    # Mock ChromaDB deletion
    monkeypatch.setattr(
        "app.routers.document.delete_document_chunks",
        lambda document_id, user_id: None
    )

    response = await client.delete(
        f"/documents/{document.id}"
    )
    assert response.status_code == 200
    assert response.json()["message"] == "Document deleted successfully"

    # Check physical file is deleted
    assert not file_path.exists()

    # Check database record is deleted
    result = await db_session.get(Document, document.id)
    assert result is None


# TEST 2: Document does not exist
@pytest.mark.asyncio
async def test_delete_document_not_found(authenticated_client):

    client, user = authenticated_client

    response = await client.delete("/documents/9999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Document not found"


# TEST 3: Cannot delete another user's document
@pytest.mark.asyncio
async def test_delete_other_user_document(
    authenticated_client,
    db_session
):

    client, user_a = authenticated_client

    # Create another user
    user_b = User(
        username="OtherUser",
        email="other_test@example.com",
        hashed_password="hashed_password",
        is_active=True
    )

    db_session.add(user_b)
    await db_session.commit()
    await db_session.refresh(user_b)

    # Create document belonging to User B
    document = Document(
        user_id=user_b.id,
        filename="other.pdf",
        file_path="other.pdf",
        status="completed"
    )

    db_session.add(document)
    await db_session.commit()
    await db_session.refresh(document)

    response = await client.delete(
        f"/documents/{document.id}"
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Document not found"

    # Verify document still exists
    result = await db_session.get(Document, document.id)
    assert result is not None
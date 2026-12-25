import pytest


@pytest.mark.asyncio
async def test_profile_route_returns_authenticated_user(authenticated_client):
    client, user = authenticated_client

    response = await client.get("/protected/profile")

    assert response.status_code == 200
    assert response.json() == {
        "id": user.id,
        "username": user.username,
        "email": user.email,
    }

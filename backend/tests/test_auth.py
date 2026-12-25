
import pytest


@pytest.mark.asyncio
async def test_register_user_success(client):

    response = await client.post(
        "/auth/register",
        json={
            "username": "Dimple",
            "email": "dimple_test@example.com",
            "password": "Password@123"
        }
    )

    assert response.status_code == 201

    data = response.json()

    assert data["username"] == "Dimple"
    assert data["email"] == "dimple_test@example.com"
    assert "id" in data


#2. Test duplicate email registration – 409 Conflict
@pytest.mark.asyncio
async def test_register_duplicate_email(client):

    user_data = {
        "username": "Dimple",
        "email": "duplicate@example.com",
        "password": "Password@123"
    }

    # First registration
    response1 = await client.post(
        "/auth/register",
        json=user_data
    )

    assert response1.status_code == 201

    # Second registration with same email
    response2 = await client.post(
        "/auth/register",
        json=user_data
    )

    assert response2.status_code == 409

#3. Test login with correct credentials – 200 OK
@pytest.mark.asyncio
async def test_login_success(client):

    # Register user
    await client.post(
        "/auth/register",
        json={
            "username": "Dimple",
            "email": "login@example.com",
            "password": "Password@123"
        }
    )

    # Login
    response = await client.post(
        "/auth/login",
        data={
            "username": "login@example.com",
            "password": "Password@123"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert "access_token" in data
    assert "refresh_token" in data
    assert data["token_type"] == "bearer"

#4. Test login with incorrect password – 401 Unauthorized

@pytest.mark.asyncio
async def test_login_wrong_password(client):

    # Register user
    await client.post(
        "/auth/register",
        json={
            "username": "Dimple",
            "email": "wrongpass@example.com",
            "password": "Password@123"
        }
    )

    # Login with incorrect password
    response = await client.post(
        "/auth/login",
        data={
            "username": "wrongpass@example.com",
            "password": "WrongPassword@123"
        }
    )

    assert response.status_code == 401

    assert response.json()["detail"] == "Invalid email or password"

#5. Test login with nonexistent email – 401 Unauthorized
@pytest.mark.asyncio
async def test_login_user_not_found(client):

    response = await client.post(
        "/auth/login",
        data={
            "username": "unknown@example.com",
            "password": "Password@123"
        }
    )

    assert response.status_code == 401

    assert response.json()["detail"] == "Invalid email or password"

#6. Test login with inactive account – 403 Forbidden
@pytest.mark.asyncio
async def test_login_inactive_user(client, db_session):

    from sqlalchemy import select
    from app.models.user import User

    # Register user
    await client.post(
        "/auth/register",
        json={
            "username": "Dimple",
            "email": "inactive@example.com",
            "password": "Password@123"
        }
    )

    # Find registered user
    result = await db_session.execute(
        select(User).where(
            User.email == "inactive@example.com"
        )
    )

    user = result.scalar_one()

    # Deactivate account
    user.is_active = False

    await db_session.commit()

    # Attempt login
    response = await client.post(
        "/auth/login",
        data={
            "username": "inactive@example.com",
            "password": "Password@123"
        }
    )

    assert response.status_code == 403

    assert response.json()["detail"] == "Account is inactive"
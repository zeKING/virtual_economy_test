import pytest
from httpx import AsyncClient

from app.users.schemas import SUserLoginResponse, SCurrentUser


@pytest.mark.asyncio
async def test_register_login_me(client, session):

    email = "test@gmail.com"
    password = "test"
    register = client.post("/auth/register",
                                 json={"username": "test",
                                       "email": "test@gmail.com",
                                       "password": "test"})

    assert register.status_code == 201
    assert SUserLoginResponse.model_validate(register.json())
    await session.rollback()
    login = client.post('/auth/login', json={
        'email': email,
        'password': password
    })

    assert login.status_code == 200
    assert SUserLoginResponse.model_validate(register.json())

    token = login.json()['access_token']
    current_user = client.get('/users/me',
                                    headers={'Authorization': token})

    assert current_user.status_code == 200
    assert SCurrentUser.model_validate(current_user.json())

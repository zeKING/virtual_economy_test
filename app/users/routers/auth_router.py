from starlette.requests import Request

from app.users.dependencies import get_user_service, get_auth_service
from app.users.exceptions import TokenAbsentException
from app.users.services.auth_service import AuthService

from app.users.schemas import SUserToken, SUserLogin, SUserLoginResponse, SUserRegister
from fastapi import APIRouter, Response, Depends

from app.users.services.user_service import UserService

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=SUserLoginResponse, status_code=201)
async def register(data: SUserRegister, response: Response, service: UserService = Depends(get_user_service)):

    user = await service.register(data.model_dump())

    access_token = AuthService.create_access_token(user.id)
    refresh_token = AuthService.create_refresh_token(user.id)

    response.set_cookie('access_token', access_token)
    response.set_cookie('refresh_token', refresh_token, httponly=True, secure=True)

    return {'access_token': access_token, 'user': user}


@router.post("/login", response_model=SUserLoginResponse)
async def login(data: SUserLogin, response: Response, service: AuthService = Depends(get_auth_service)):
    user = await service.authenticate_user(data.email, data.password)

    access_token = AuthService.create_access_token(user.id)
    refresh_token = AuthService.create_refresh_token(user.id)

    response.set_cookie('access_token', access_token)
    response.set_cookie('refresh_token', refresh_token, httponly=True, secure=True)

    return {'access_token': access_token, 'user': user}


@router.post("/refresh", response_model=SUserToken)
async def refresh_access_token(request: Request, response: Response):
    refresh_token = request.cookies.get('refresh_token')
    if refresh_token is None:
        raise TokenAbsentException

    access_token = AuthService.refresh_access_token(refresh_token)
    response.set_cookie('access_token', access_token)

    return {"access_token": access_token}


@router.post("/logout")
async def logout(response: Response):
    response.delete_cookie("access_token")
    response.delete_cookie("refresh_token")
    return {"detail": "success"}

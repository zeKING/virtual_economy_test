from app.config import settings
from app.users.models import User, Role
from app.users.repositories import UserRepository
from app.users.services.auth_service import AuthService


class UserSeeder:

    @staticmethod
    async def run(session):

        user_repo = UserRepository(session)
        await user_repo.get_or_create(filter=User.username == settings.SUPERUSER_USERNAME,
                                      username=settings.SUPERUSER_USERNAME,
                                      email=settings.SUPERUSER_EMAIL,
                                      password=AuthService.get_hashed_password(settings.SUPERUSER_PASSWORD),
                                      role=Role.ADMIN
                                      )

from typing import List, Optional

from fastapi.exceptions import HTTPException

from app.core.crud import CRUDBase
from app.models.admin import Users, Role
from app.schemas.users import UserCreate, UserUpdate
from app.utils.password import get_password_hash

from .role import role_controller


class UsersController(CRUDBase[Users, UserCreate, UserUpdate]):
    def __init__(self):
        super().__init__(model=Users)

    async def get_by_email(self, email: str) -> Optional[Users]:
        return await self.model.filter(email=email).first()

    async def get_by_username(self, username: str) -> Optional[Users]:
        user = await self.model.filter(emp_number=username).first()
        if not user:
            user = await self.model.filter(name=username).first()
        return user

    async def create_user(self, obj_in: UserCreate) -> Users:
        obj_in.password_hash = get_password_hash(password=obj_in.password)
        obj = await self.create(obj_in)
        return obj

    async def update_last_login(self, id: int) -> None:
        user = await self.model.get(id=id)
        from datetime import datetime
        user.last_login = datetime.now()
        await user.save()

    async def update_roles(self, user: Users, role_ids: List[int]) -> None:
        await user.roles.clear()
        for role_id in role_ids:
            role_obj = await role_controller.get(id=role_id)
            await user.roles.add(role_obj)

    async def reset_password(self, user_id: int):
        user_obj = await self.get(id=user_id)
        user_obj.password_hash = get_password_hash(password="123456")
        await user_obj.save()


users_controller = UsersController()

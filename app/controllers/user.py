from datetime import datetime
from typing import List, Optional, Union

from fastapi.exceptions import HTTPException

from app.core.crud import CRUDBase
from app.models.admin import User, Users
from app.schemas.login import CredentialsSchema
from app.schemas.users import UserCreate, UserUpdate
from app.utils.password import get_password_hash, verify_password

from .role import role_controller


class UserController(CRUDBase[User, UserCreate, UserUpdate]):
    def __init__(self):
        super().__init__(model=User)

    async def get_by_email(self, email: str) -> Optional[User]:
        return await self.model.filter(email=email).first()

    async def get_by_username(self, username: str) -> Optional[User]:
        return await self.model.filter(username=username).first()

    async def create_user(self, obj_in: UserCreate) -> User:
        obj_in.password = get_password_hash(password=obj_in.password)
        obj = await self.create(obj_in)
        return obj

    async def update_last_login(self, id: int) -> None:
        user = await self.model.get(id=id)
        user.last_login = datetime.now()
        await user.save()

    async def authenticate(self, credentials: CredentialsSchema) -> Union[User, Users, None]:
            """
            用户认证：先尝试从 user 表（管理员）登录，失败则尝试从 users 表（普通员工）登录
            """
            try:
                # 1. 首先尝试从 user 表（管理员账户）验证
                admin_user = await self.model.filter(username=credentials.username).first()
                if admin_user:
                    verified = verify_password(credentials.password, admin_user.password)
                    if verified:
                        if not admin_user.is_active:
                            raise HTTPException(status_code=400, detail="用户已被禁用")
                        return admin_user
                
                # 2. 如果管理员表没有找到，尝试从 users 表（普通员工）验证
                from app.controllers.users import users_controller
                employee_user = await users_controller.get_by_username(credentials.username)
                if employee_user:
                    verified = verify_password(credentials.password, employee_user.password_hash)
                    if verified:
                        if not employee_user.is_active:
                            raise HTTPException(status_code=400, detail="用户已被禁用")
                        return employee_user
                
                # 3. 都没找到，返回错误
                raise HTTPException(status_code=400, detail="无效的用户名或密码")
                
            except HTTPException:
                raise
            except Exception as e:
                from app.log import logger
                logger.error(f"Authentication error: {str(e)}")
                raise HTTPException(status_code=400, detail="登录失败，请重试")

    async def update_roles(self, user: User, role_ids: List[int]) -> None:
        await user.roles.clear()
        for role_id in role_ids:
            role_obj = await role_controller.get(id=role_id)
            await user.roles.add(role_obj)

    async def reset_password(self, user_id: int):
        user_obj = await self.get(id=user_id)
        if user_obj.is_superuser:
            raise HTTPException(status_code=403, detail="不允许重置超级管理员密码")
        user_obj.password = get_password_hash(password="123456")
        await user_obj.save()


user_controller = UserController()
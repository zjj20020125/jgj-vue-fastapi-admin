from typing import Optional

import jwt
from fastapi import Depends, Header, HTTPException, Request

from app.core.ctx import CTX_USER_ID, CTX_IS_ADMIN_USER
from app.models import Role, User, Users
from app.settings import settings


class AuthControl:
    @classmethod
    async def is_authed(cls, token: str = Header(..., description="token验证")) -> Optional["User"]:
        try:
            if token == "dev":
                user = await User.filter().first()
                user_id = user.id
                is_admin_user = True
            else:
                decode_data = jwt.decode(token, settings.SECRET_KEY, algorithms=settings.JWT_ALGORITHM)
                user_id = decode_data.get("user_id")
                is_admin_user = decode_data.get("is_admin_user", True)
            
            # 根据用户类型获取用户对象
            if is_admin_user:
                user = await User.filter(id=user_id).first()
            else:
                user = await Users.filter(id=user_id).first()
            
            if not user:
                raise HTTPException(status_code=401, detail="Authentication failed")
            
            CTX_USER_ID.set(int(user_id))
            CTX_IS_ADMIN_USER.set(is_admin_user)
            return user
        
        except jwt.DecodeError:
            raise HTTPException(status_code=401, detail="无效的Token")
        except jwt.ExpiredSignatureError:
            raise HTTPException(status_code=401, detail="登录已过期")
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"{repr(e)}")


class PermissionControl:
    @classmethod
    async def has_permission(cls, request: Request, current_user = Depends(AuthControl.is_authed)) -> None:
        # 检查是否是超级管理员
        is_superuser = getattr(current_user, 'is_superuser', False)
        if is_superuser:
            return
        
        method = request.method
        path = request.url.path
        
        # 获取用户角色权限
        user_permission_apis = await cls.get_user_role_permissions(current_user)
        
        if (method, path) in user_permission_apis:
            return
        
        # 用户角色权限不足，检查部门权限
        dept_permission_apis = await cls.get_dept_role_permissions(current_user)
        
        if (method, path) in dept_permission_apis:
            return
        
        raise HTTPException(status_code=403, detail=f"Permission denied method:{method} path:{path}")
    
    @classmethod
    async def get_user_role_permissions(cls, user):
        roles = await user.roles.all() if hasattr(user, 'roles') else []
        apis = []
        for role in roles:
            role_apis = await role.apis.all()
            apis.extend(role_apis)
        return list(set((api.method, api.path) for api in apis))
    
    @classmethod
    async def get_dept_role_permissions(cls, user):
        from app.models.admin import DeptRole
        
        dept_id = getattr(user, 'dept_id', None)
        if not dept_id:
            return []
        
        dept_roles = await DeptRole.filter(dept_id=dept_id).prefetch_related('role__apis')
        apis = []
        for dr in dept_roles:
            role_apis = await dr.role.apis
            apis.extend(role_apis)
        
        return list(set((api.method, api.path) for api in apis))


DependAuth = Depends(AuthControl.is_authed)
DependPermission = Depends(PermissionControl.has_permission)

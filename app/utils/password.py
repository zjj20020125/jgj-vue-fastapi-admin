import hashlib
from passlib import pwd
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["argon2"], deprecated="auto")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    验证密码，支持多种哈希算法：
    - 优先尝试 argon2 算法
    - 如果失败，尝试 MD5（兼容旧数据）
    """
    # 首先尝试 argon2 验证
    try:
        if pwd_context.verify(plain_password, hashed_password):
            return True
    except Exception:
        pass
    
    # 如果 argon2 失败，尝试 MD5 验证（兼容旧数据）
    try:
        md5_hash = hashlib.md5(plain_password.encode('utf-8')).hexdigest()
        # 处理可能的截断情况（数据库中可能只存储了部分哈希值）
        if md5_hash.startswith(hashed_password) or hashed_password.startswith(md5_hash):
            return True
    except Exception:
        pass
    
    return False


def get_password_hash(password: str) -> str:
    """生成密码哈希，使用 argon2 算法"""
    return pwd_context.hash(password)


def generate_password() -> str:
    return pwd.genword()

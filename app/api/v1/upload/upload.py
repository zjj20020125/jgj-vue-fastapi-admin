import os
import uuid
from datetime import datetime
from pathlib import Path
from typing import List

from fastapi import APIRouter, File, UploadFile, HTTPException, Depends
from fastapi.responses import JSONResponse

from app.core.dependency import DependAuth
from app.models.admin import User
from app.log import logger

router = APIRouter()

# 配置上传目录
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

# 支持的文件类型
ALLOWED_EXTENSIONS = {
    '.xlsx', '.xls', '.csv',  # Excel和CSV文件
    '.pdf', '.doc', '.docx',  # 文档文件
    '.jpg', '.jpeg', '.png', '.gif', '.bmp',  # 图片文件
    '.txt', '.json', '.xml'   # 文本文件
}

def allowed_file(filename: str) -> bool:
    """检查文件扩展名是否允许"""
    return Path(filename).suffix.lower() in ALLOWED_EXTENSIONS

@router.post("/file")
async def upload_file(
    file: UploadFile = File(...),
    current_user: User = DependAuth
):
    """
    上传单个文件
    """
    try:
        # 检查文件类型
        if not allowed_file(file.filename):
            raise HTTPException(
                status_code=400, 
                detail=f"不支持的文件类型。支持的类型: {', '.join(ALLOWED_EXTENSIONS)}"
            )
        
        # 生成唯一文件名
        file_extension = Path(file.filename).suffix
        unique_filename = f"{uuid.uuid4().hex}{file_extension}"
        
        # 创建用户专属目录
        user_upload_dir = UPLOAD_DIR / f"user_{current_user.id}"
        user_upload_dir.mkdir(exist_ok=True)
        
        # 完整文件路径
        file_path = user_upload_dir / unique_filename
        
        # 保存文件
        with open(file_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)
        
        # 记录日志
        logger.info(f"用户 {current_user.username} 上传文件: {file.filename} -> {unique_filename}")
        
        return JSONResponse(
            status_code=200,
            content={
                "code": 200,
                "msg": "文件上传成功",
                "data": {
                    "original_filename": file.filename,
                    "saved_filename": unique_filename,
                    "file_path": str(file_path),
                    "file_size": len(content),
                    "upload_time": datetime.now().isoformat()
                }
            }
        )
        
    except Exception as e:
        logger.error(f"文件上传失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"文件上传失败: {str(e)}")

@router.post("/files")
async def upload_multiple_files(
    files: List[UploadFile] = File(...),
    current_user: User = DependAuth
):
    """
    批量上传文件
    """
    try:
        uploaded_files = []
        failed_files = []
        
        for file in files:
            try:
                # 检查文件类型
                if not allowed_file(file.filename):
                    failed_files.append({
                        "filename": file.filename,
                        "reason": f"不支持的文件类型"
                    })
                    continue
                
                # 生成唯一文件名
                file_extension = Path(file.filename).suffix
                unique_filename = f"{uuid.uuid4().hex}{file_extension}"
                
                # 创建用户专属目录
                user_upload_dir = UPLOAD_DIR / f"user_{current_user.id}"
                user_upload_dir.mkdir(exist_ok=True)
                
                # 完整文件路径
                file_path = user_upload_dir / unique_filename
                
                # 保存文件
                with open(file_path, "wb") as buffer:
                    content = await file.read()
                    buffer.write(content)
                
                uploaded_files.append({
                    "original_filename": file.filename,
                    "saved_filename": unique_filename,
                    "file_path": str(file_path),
                    "file_size": len(content)
                })
                
            except Exception as e:
                failed_files.append({
                    "filename": file.filename,
                    "reason": str(e)
                })
        
        # 记录日志
        logger.info(f"用户 {current_user.username} 批量上传文件: 成功 {len(uploaded_files)} 个, 失败 {len(failed_files)} 个")
        
        return JSONResponse(
            status_code=200,
            content={
                "code": 200,
                "msg": f"批量上传完成: 成功 {len(uploaded_files)} 个, 失败 {len(failed_files)} 个",
                "data": {
                    "successful_uploads": uploaded_files,
                    "failed_uploads": failed_files,
                    "upload_time": datetime.now().isoformat()
                }
            }
        )
        
    except Exception as e:
        logger.error(f"批量文件上传失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"批量文件上传失败: {str(e)}")

@router.get("/files")
async def list_uploaded_files(
    current_user: User = DependAuth
):
    """
    获取用户上传的文件列表
    """
    try:
        user_upload_dir = UPLOAD_DIR / f"user_{current_user.id}"
        
        if not user_upload_dir.exists():
            return JSONResponse(
                status_code=200,
                content={
                    "code": 200,
                    "msg": "暂无上传文件",
                    "data": []
                }
            )
        
        files = []
        for file_path in user_upload_dir.iterdir():
            if file_path.is_file():
                stat = file_path.stat()
                files.append({
                    "filename": file_path.name,
                    "original_filename": file_path.name,  # 这里应该存储原始文件名
                    "file_size": stat.st_size,
                    "upload_time": datetime.fromtimestamp(stat.st_mtime).isoformat(),
                    "file_path": str(file_path)
                })
        
        # 按上传时间排序
        files.sort(key=lambda x: x["upload_time"], reverse=True)
        
        return JSONResponse(
            status_code=200,
            content={
                "code": 200,
                "msg": "获取文件列表成功",
                "data": files
            }
        )
        
    except Exception as e:
        logger.error(f"获取文件列表失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"获取文件列表失败: {str(e)}")

@router.delete("/file/{filename}")
async def delete_file(
    filename: str,
    current_user: User = DependAuth
):
    """
    删除上传的文件
    """
    try:
        user_upload_dir = UPLOAD_DIR / f"user_{current_user.id}"
        file_path = user_upload_dir / filename
        
        if not file_path.exists():
            raise HTTPException(status_code=404, detail="文件不存在")
        
        # 删除文件
        file_path.unlink()
        
        logger.info(f"用户 {current_user.username} 删除文件: {filename}")
        
        return JSONResponse(
            status_code=200,
            content={
                "code": 200,
                "msg": "文件删除成功"
            }
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"文件删除失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"文件删除失败: {str(e)}")
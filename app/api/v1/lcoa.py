"""
LCOA系统 API 路由
"""
from fastapi import APIRouter, HTTPException, Depends
from typing import List, Optional
from app.models.lcoa import Lcoa, SysNodeal, SysClub, SysXiangxi
from app.schemas.lcoa import (
    LcoaResponse, SysNodealResponse, SysClubResponse, SysXiangxiResponse,
    CountResponse, LatestDateResponse, DailyStatsItem
)
from app.core.dependency import AuthControl
from tortoise.expressions import Q

router = APIRouter()


# ==================== LCOA表接口 ====================

@router.get("/lcoa/count", response_model=CountResponse)
async def get_lcoa_count(current_user: dict = Depends(AuthControl.is_authed)):
    """获取 LCOA 表数据总条数"""
    try:
        total = await Lcoa.all().count()
        return {"total": total}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"统计失败：{str(e)}")


@router.get("/lcoa", response_model=List[LcoaResponse])
async def get_all_lcoa(current_user: dict = Depends(AuthControl.is_authed)):
    """获取 LCOA 表所有数据"""
    try:
        data = await Lcoa.all().order_by("-id")
        return [await item.to_dict() for item in data]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"查询失败：{str(e)}")


# ==================== SysNodeal表接口 ====================

@router.get("/sys_nodeal/count", response_model=CountResponse)
async def get_sys_nodeal_count(current_user: dict = Depends(AuthControl.is_authed)):
    """获取未处理流程数据总条数"""
    try:
        total = await SysNodeal.all().count()
        return {"total": total}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"统计失败：{str(e)}")


@router.get("/sys_nodeal", response_model=List[SysNodealResponse])
async def get_all_sys_nodeal(current_user: dict = Depends(AuthControl.is_authed)):
    """获取所有未处理流程详细数据"""
    try:
        data = await SysNodeal.all().order_by("-id")
        return [await item.to_dict() for item in data]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"查询失败：{str(e)}")


# ==================== SysClub表接口 ====================

@router.get("/sys_club/latest_date", response_model=LatestDateResponse)
async def get_sys_club_latest_date(current_user: dict = Depends(AuthControl.is_authed)):
    """获取 SysClub表最新日期"""
    try:
        latest_record = await SysClub.all().order_by("-extracted_date").first()
        if not latest_record:
            return {"latest_date": ""}
        
        # 转换为月日格式
        from datetime import datetime
        try:
            date_obj = datetime.strptime(latest_record.extracted_date, "%Y-%m-%d")
            latest_date = f"{date_obj.month:02d}月{date_obj.day:02d}日"
        except:
            latest_date = latest_record.extracted_date
        
        return {"latest_date": latest_date}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"查询失败：{str(e)}")


@router.get("/sys_club/latest", response_model=List[SysClubResponse])
async def get_sys_club_latest(current_user: dict = Depends(AuthControl.is_authed)):
    """获取最新日期的部门人员分布数据"""
    try:
        # 先获取最新日期
        latest_record = await SysClub.all().order_by("-extracted_date").first()
        if not latest_record:
            return []
        
        # 再获取该日期的所有记录
        data = await SysClub.filter(extracted_date=latest_record.extracted_date).order_by("department")
        return [await item.to_dict() for item in data]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"查询失败：{str(e)}")


# ==================== SysXiangxi表接口 ====================

@router.get("/sys_xiangxi/latest_date", response_model=LatestDateResponse)
async def get_sys_xiangxi_latest_date(current_user: dict = Depends(AuthControl.is_authed)):
    """获取 SysXiangxi表最新日期"""
    try:
        latest_record = await SysXiangxi.all().order_by("-extracted_date").first()
        if not latest_record:
            return {"latest_date": ""}
        
        # 转换为月日格式
        from datetime import datetime
        try:
            date_obj = datetime.strptime(latest_record.extracted_date, "%Y-%m-%d")
            latest_date = f"{date_obj.month:02d}月{date_obj.day:02d}日"
        except:
            latest_date = latest_record.extracted_date
        
        return {"latest_date": latest_date}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"查询失败：{str(e)}")


@router.get("/sys_xiangxi/latest")
async def get_sys_xiangxi_latest(current_user: dict = Depends(AuthControl.is_authed)):
    """获取最新日期的详细信息数据"""
    try:
        # 先获取最新日期
        latest_record = await SysXiangxi.all().order_by("-extracted_date").first()
        if not latest_record:
            return []
        
        # 再获取该日期的所有记录，并转换为前端需要的字段名
        data = await SysXiangxi.filter(extracted_date=latest_record.extracted_date).order_by("id")
        
        result = []
        for item in data:
            result.append({
                "时间": item.extracted_date,
                "姓名": item.node_operator,
                "部门": item.department,
                "流程状态": item.node_operation_type,
                "数量": item.quantity
            })
        
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"查询失败：{str(e)}")


@router.get("/sys_xiangxi/daily_stats", response_model=List[DailyStatsItem])
async def get_sys_xiangxi_daily_stats(current_user: dict = Depends(AuthControl.is_authed)):
    """获取最近七天数据统计"""
    try:
        # 按日期分组统计（最近 7 天）
        all_data = await SysXiangxi.all().order_by("-extracted_date")
        
        # 手动分组统计
        stats_dict = {}
        for item in all_data:
            date = item.extracted_date
            if date not in stats_dict:
                stats_dict[date] = 0
            stats_dict[date] += 1
        
        # 取最近 7 天
        sorted_dates = sorted(stats_dict.keys(), reverse=True)[:7]
        
        result = [
            {"date": date, "count": stats_dict[date]}
            for date in sorted_dates
        ]
        
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"统计失败：{str(e)}")

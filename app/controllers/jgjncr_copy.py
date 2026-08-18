from typing import Tuple, Optional, List
from app.schemas.jgjncr_copy import JgjNcrCreate, JgjNcrUpdate
import json
from datetime import datetime, date


class JgjNcrController:
    async def create_ncr(self, ncr_create: JgjNcrCreate, current_user=None):
        """创建NCR记录"""
        # 延迟导入模型
        from app.models.jgjncr_copy import JgjNcrCopy
        
        # 处理缺陷照片字段
        if ncr_create.defect_photos is None:
            ncr_create.defect_photos = '[]'
        elif not isinstance(ncr_create.defect_photos, str):
            ncr_create.defect_photos = json.dumps(ncr_create.defect_photos)
        
        ncr_dict = ncr_create.dict()
        ncr_dict['discovery_date'] = ncr_dict['discovery_date'].strftime('%Y-%m-%d') if ncr_dict['discovery_date'] else None
        if ncr_dict['inspection_date']:
            ncr_dict['inspection_date'] = ncr_dict['inspection_date'].strftime('%Y-%m-%d')
        if ncr_dict['action_deadline']:
            ncr_dict['action_deadline'] = ncr_dict['action_deadline'].strftime('%Y-%m-%d')
        
        return await JgjNcrCopy.create(**ncr_dict)

    async def get_ncr(self, ncr_id: int):
        """获取NCR详情"""
        from app.models.jgjncr_copy import JgjNcrCopy
        return await JgjNcrCopy.get_or_none(id=ncr_id)

    async def get_ncr_with_history(self, ncr_id: int):
        """获取NCR详情（简化版本）"""
        return await self.get_ncr(ncr_id)

    async def update_ncr(self, ncr_id: int, ncr_update: JgjNcrUpdate, current_user=None):
        """更新NCR记录"""
        from app.models.jgjncr_copy import JgjNcrCopy
        db_ncr = await self.get_ncr(ncr_id)
        if db_ncr:
            update_data = ncr_update.dict(exclude_unset=True)
            
            # 更新实际数据
            for field, value in update_data.items():
                setattr(db_ncr, field, value)
            await db_ncr.save()
        return db_ncr

    async def delete_ncr(self, ncr_id: int):
        """删除NCR记录"""
        from app.models.jgjncr_copy import JgjNcrCopy
        db_ncr = await self.get_ncr(ncr_id)
        if db_ncr:
            await db_ncr.delete()
            return True
        return False

    async def get_ncrs(
        self, 
        page: int = 1, 
        page_size: int = 10, 
        is_active: Optional[bool] = None,
        status: Optional[str] = None,
        priority: Optional[str] = None,
        project_name: Optional[str] = None,
        defect_type: Optional[str] = None,
        inspector: Optional[str] = None
    ) -> Tuple[int, list]:
        """获取NCR列表"""
        from app.models.jgjncr_copy import JgjNcrCopy
        
        search = {}
        
        # 应用过滤条件
        if is_active is not None:
            search['is_active'] = is_active
        if status:
            search['status__icontains'] = status
        if priority:
            search['priority__icontains'] = priority
        if project_name:
            search['project_name__icontains'] = project_name
        if defect_type:
            search['defect_type__icontains'] = defect_type
        if inspector:
            search['inspector__icontains'] = inspector
        
        total = await JgjNcrCopy.filter(**search).count()
        ncrs = await JgjNcrCopy.filter(**search).offset((page - 1) * page_size).limit(page_size).order_by('-created_at')
        return total, ncrs

    async def get_ncr_statistics(self):
        """获取NCR统计信息"""
        from app.models.jgjncr_copy import JgjNcrCopy
        from tortoise.functions import Avg, Sum
        from datetime import datetime, timedelta
        
        try:
            # 基础统计数据
            total_count = await JgjNcrCopy.all().count()
            pending_count = await JgjNcrCopy.filter(status="待处理").count()
            processing_count = await JgjNcrCopy.filter(status="处理中").count()
            completed_count = await JgjNcrCopy.filter(status="已完成").count()
            closed_count = await JgjNcrCopy.filter(status="关闭").count()
            
            high_priority_count = await JgjNcrCopy.filter(priority="高").count()
            medium_priority_count = await JgjNcrCopy.filter(priority="中").count()
            low_priority_count = await JgjNcrCopy.filter(priority="低").count()
            
            # 平均解决天数（从发现到关闭）
            completed_ncrs = await JgjNcrCopy.filter(status="关闭").all()
            resolution_days = []
            for ncr in completed_ncrs:
                if ncr.discovery_date and ncr.closure_date:
                    days = (ncr.closure_date - ncr.discovery_date).days
                    resolution_days.append(days)
            
            avg_resolution_days = sum(resolution_days) / len(resolution_days) if resolution_days else 0
            
            # 成本影响总计
            cost_result = await JgjNcrCopy.all().aggregate(Sum('cost_impact'))
            cost_impact_total = float(cost_result['cost_impact__sum']) if cost_result['cost_impact__sum'] else 0.0
            
            # 添加今日、本周、本月统计
            now = datetime.now()
            today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
            week_start = today_start - timedelta(days=now.weekday())
            month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
            
            today_count = await JgjNcrCopy.filter(created_at__gte=today_start).count()
            week_count = await JgjNcrCopy.filter(created_at__gte=week_start).count()
            month_count = await JgjNcrCopy.filter(created_at__gte=month_start).count()
            
            return {
                "total_count": total_count,
                "pending_count": pending_count,
                "processing_count": processing_count,
                "completed_count": completed_count,
                "closed_count": closed_count,
                "high_priority_count": high_priority_count,
                "medium_priority_count": medium_priority_count,
                "low_priority_count": low_priority_count,
                "avg_resolution_days": round(avg_resolution_days, 1),
                "cost_impact_total": round(cost_impact_total, 2),
                "today_count": today_count,
                "week_count": week_count,
                "month_count": month_count,
                "daily_count": today_count,
                "weekly_count": week_count,
                "monthly_count": month_count
            }
        except Exception as e:
            print(f"获取统计信息时发生错误: {str(e)}")
            # 返回默认值以防出错
            return {
                "total_count": 0,
                "pending_count": 0,
                "processing_count": 0,
                "completed_count": 0,
                "closed_count": 0,
                "high_priority_count": 0,
                "medium_priority_count": 0,
                "low_priority_count": 0,
                "avg_resolution_days": 0,
                "cost_impact_total": 0,
                "today_count": 0,
                "week_count": 0,
                "month_count": 0,
                "daily_count": 0,
                "weekly_count": 0,
                "monthly_count": 0
            }

    async def get_monthly_statistics(self):
        """获取月度统计数据分析"""
        from app.models.jgjncr_copy import JgjNcrCopy
        from datetime import datetime, timedelta
        from tortoise import connections
        
        try:
            # 获取当前时间和计算月份范围
            now = datetime.now()
            current_month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
            last_month_start = (current_month_start - timedelta(days=1)).replace(day=1)
            last_month_end = current_month_start - timedelta(days=1)
            two_months_ago_start = (last_month_start - timedelta(days=1)).replace(day=1)
            
            # 使用原始SQL查询，基于实际的数据库字段
            try:
                conn = connections.get('mysql')
                
                # 统计总数量
                total_result = await conn.execute_query('SELECT COUNT(*) as count FROM jgjncr_copy')
                total_count = total_result[1][0]['count']
                
                # 统计本月数量（使用cjrq字段）
                current_month_sql = '''
                SELECT COUNT(*) as count FROM jgjncr_copy 
                WHERE cjrq >= %s
                '''
                current_result = await conn.execute_query(current_month_sql, [current_month_start.strftime('%Y-%m-%d')])
                current_month_count = current_result[1][0]['count']
                
                # 统计上月数量
                last_month_sql = '''
                SELECT COUNT(*) as count FROM jgjncr_copy 
                WHERE cjrq >= %s AND cjrq <= %s
                '''
                last_result = await conn.execute_query(last_month_sql, [
                    last_month_start.strftime('%Y-%m-%d'), 
                    last_month_end.strftime('%Y-%m-%d')
                ])
                last_month_count = last_result[1][0]['count']
                
                # 统计前两个月数量
                two_months_ago_sql = '''
                SELECT COUNT(*) as count FROM jgjncr_copy 
                WHERE cjrq >= %s AND cjrq < %s
                '''
                two_months_result = await conn.execute_query(two_months_ago_sql, [
                    two_months_ago_start.strftime('%Y-%m-%d'), 
                    last_month_start.strftime('%Y-%m-%d')
                ])
                two_months_ago_count = two_months_result[1][0]['count']
                
                # 状态分布统计（使用dqjd字段）
                status_sql = '''
                SELECT 
                    SUM(CASE WHEN dqjd LIKE '%待处理%' THEN 1 ELSE 0 END) as pending,
                    SUM(CASE WHEN dqjd LIKE '%处理中%' THEN 1 ELSE 0 END) as processing,
                    SUM(CASE WHEN dqjd LIKE '%已完成%' OR dqjd LIKE '%关闭%' THEN 1 ELSE 0 END) as completed
                FROM jgjncr_copy
                '''
                status_result = await conn.execute_query(status_sql)
                status_data = status_result[1][0]
                
                status_distribution = {
                    "pending": status_data['pending'] or 0,
                    "processing": status_data['processing'] or 0,
                    "completed": status_data['completed'] or 0
                }
                
                # 优先级分布统计（使用psjb字段）
                priority_sql = '''
                SELECT 
                    SUM(CASE WHEN psjb = 'Ⅰ' THEN 1 ELSE 0 END) as high,
                    SUM(CASE WHEN psjb = 'Ⅱ' THEN 1 ELSE 0 END) as medium,
                    SUM(CASE WHEN psjb = 'Ⅲ' THEN 1 ELSE 0 END) as low
                FROM jgjncr_copy
                '''
                priority_result = await conn.execute_query(priority_sql)
                priority_data = priority_result[1][0]
                
                priority_distribution = {
                    "high": priority_data['high'] or 0,
                    "medium": priority_data['medium'] or 0,
                    "low": priority_data['low'] or 0
                }
                
            except Exception as db_error:
                # 如果原始SQL查询失败，使用ORM查询（但这可能会有问题）
                print(f"数据库查询异常: {str(db_error)}")
                raise db_error
            
            # 计算变化率
            if last_month_count > 0:
                month_change_rate = ((current_month_count - last_month_count) / last_month_count) * 100
            else:
                month_change_rate = 100 if current_month_count > 0 else 0
            
            # 计算与前两个月的变化率（趋势判断）
            if two_months_ago_count > 0:
                trend_change_rate = ((last_month_count - two_months_ago_count) / two_months_ago_count) * 100
            else:
                trend_change_rate = 0
            
            # 计算完成率
            completion_rate = round((status_distribution["completed"] / total_count * 100), 1) if total_count > 0 else 0
            
            # 计算dqjd为'3-评审'的数量
            review_count_sql = '''
            SELECT COUNT(*) as count FROM jgjncr_copy 
            WHERE dqjd = %s
            '''
            review_result = await conn.execute_query(review_count_sql, ['3-评审'])
            review_count = review_result[1][0]['count']
            
            return {
                "total_count": total_count,
                "current_month_count": current_month_count,
                "last_month_count": last_month_count,
                "month_change_rate": round(month_change_rate, 2),
                "trend_change_rate": round(trend_change_rate, 2),
                "status_distribution": status_distribution,
                "priority_distribution": priority_distribution,
                "completion_rate": completion_rate,
                "review_count": review_count,  # 添加评审数量
                "trend": "up" if month_change_rate > 0 else "down" if month_change_rate < 0 else "stable",
                "trend_description": self._get_trend_description(month_change_rate, trend_change_rate)
            }
            
        except Exception as e:
            print(f"获取月度统计时发生错误: {str(e)}")
            raise Exception(f"获取月度统计失败: {str(e)}")

    def _get_trend_description(self, month_change_rate, trend_change_rate):
        """生成趋势描述"""
        if abs(month_change_rate) < 5:
            return "基本持平"
        elif month_change_rate > 0:
            if trend_change_rate > 0:
                return "持续增长"
            else:
                return "回升趋势"
        else:
            if trend_change_rate < 0:
                return "持续下降"
            else:
                return "小幅回落"

    async def toggle_ncr_status(self, ncr_id: int):
        """切换NCR状态"""
        from app.models.jgjncr_copy import JgjNcrCopy
        db_ncr = await self.get_ncr(ncr_id)
        if db_ncr:
            status_order = ["待处理", "处理中", "已完成", "关闭"]
            current_index = status_order.index(db_ncr.status)
            next_index = (current_index + 1) % len(status_order)
            db_ncr.status = status_order[next_index]
            await db_ncr.save()
        return db_ncr


# 创建控制器实例
jgj_ncr = JgjNcrController()
"""
LCOA系统测试数据导入脚本
用于向数据库插入测试数据
"""
import sys
from pathlib import Path

# 添加项目根目录到 Python 路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

import asyncio
from app.models.lcoa import Lcoa, SysNodeal, SysClub, SysXiangxi


async def init_lcoa_data():
    """初始化 LCOA 测试数据"""
    
    # 清空现有数据（可选）
    # await Lcoa.all().delete()
    # await SysNodeal.all().delete()
    # await SysClub.all().delete()
    # await SysXiangxi.all().delete()
    
    # 1. 插入 LCOA 表测试数据
    lcoa_test_data = [
        {
            "extracted_date": "2025-03-21",
            "process_node_id": "N001",
            "process_id": "P001",
            "process_title": "采购申请流程",
            "process_name": "采购审批",
            "process_type": "采购类",
            "branch": "联诚结构件",
            "department": "采购部",
            "node_operator": "张三",
            "node_operation_type": "待处理",
            "node_name": "部门经理审批",
            "first_receive_time": "2025-03-20 09:00:00",
            "last_process_time": "2025-03-20 14:30:00",
            "total_duration": "5 小时 30 分",
            "total_timeout": "否"
        },
        {
            "extracted_date": "2025-03-21",
            "process_node_id": "N002",
            "process_id": "P002",
            "process_title": "人事调动申请",
            "process_name": "人事审批",
            "process_type": "人事类",
            "branch": "联诚结构件",
            "department": "人力资源部",
            "node_operator": "李四",
            "node_operation_type": "处理中",
            "node_name": "总经理审批",
            "first_receive_time": "2025-03-19 10:00:00",
            "last_process_time": "2025-03-20 16:00:00",
            "total_duration": "1 天 6 小时",
            "total_timeout": "否"
        }
    ]
    
    for item in lcoa_test_data:
        await Lcoa.create(**item)
    
    print(f"✓ 已插入 {len(lcoa_test_data)} 条 LCOA 测试数据")
    
    # 2. 插入 SysNodeal表测试数据
    sys_nodeal_test_data = [
        {
            "extracted_date": "2025-03-21",
            "process_node_id": "N003",
            "process_id": "P003",
            "process_title": "费用报销流程",
            "process_name": "财务审批",
            "process_type": "财务类",
            "branch": "联诚结构件",
            "department": "财务部",
            "node_operator": "王五",
            "node_operation_type": "待处理",
            "node_name": "财务总监审批",
            "first_receive_time": "2025-03-21 08:30:00",
            "last_process_time": "2025-03-21 11:00:00",
            "total_duration": "2 小时 30 分",
            "total_timeout": "否"
        },
        {
            "extracted_date": "2025-03-21",
            "process_node_id": "N004",
            "process_id": "P004",
            "process_title": "设备维修申请",
            "process_name": "设备维修审批",
            "process_type": "设备类",
            "branch": "联诚结构件",
            "department": "设备部",
            "node_operator": "赵六",
            "node_operation_type": "待处理",
            "node_name": "部门主管审批",
            "first_receive_time": "2025-03-20 14:00:00",
            "last_process_time": "2025-03-21 09:00:00",
            "total_duration": "19 小时",
            "total_timeout": "是"
        },
        {
            "extracted_date": "2025-03-20",
            "process_node_id": "N005",
            "process_id": "P005",
            "process_title": "办公用品采购",
            "process_name": "行政采购审批",
            "process_type": "行政类",
            "branch": "联诚结构件",
            "department": "综合管理部",
            "node_operator": "钱七",
            "node_operation_type": "已处理",
            "node_name": "行政总监审批",
            "first_receive_time": "2025-03-19 09:00:00",
            "last_process_time": "2025-03-20 17:00:00",
            "total_duration": "1 天 8 小时",
            "total_timeout": "否"
        }
    ]
    
    for item in sys_nodeal_test_data:
        await SysNodeal.create(**item)
    
    print(f"✓ 已插入 {len(sys_nodeal_test_data)} 条 SysNodeal 测试数据")
    
    # 3. 插入 SysClub 表测试数据
    sys_club_test_data = [
        {
            "extracted_date": "2025-03-21",
            "department": "采购部",
            "personnel_count": "15",
            "timeout_count": "2"
        },
        {
            "extracted_date": "2025-03-21",
            "department": "生产部",
            "personnel_count": "45",
            "timeout_count": "5"
        },
        {
            "extracted_date": "2025-03-21",
            "department": "财务部",
            "personnel_count": "12",
            "timeout_count": "1"
        },
        {
            "extracted_date": "2025-03-21",
            "department": "人力资源部",
            "personnel_count": "8",
            "timeout_count": "0"
        },
        {
            "extracted_date": "2025-03-21",
            "department": "设备部",
            "personnel_count": "20",
            "timeout_count": "3"
        },
        {
            "extracted_date": "2025-03-21",
            "department": "综合管理部",
            "personnel_count": "10",
            "timeout_count": "1"
        }
    ]
    
    for item in sys_club_test_data:
        await SysClub.create(**item)
    
    print(f"✓ 已插入 {len(sys_club_test_data)} 条 SysClub 测试数据")
    
    # 4. 插入 SysXiangxi 表测试数据
    sys_xiangxi_test_data = [
        {
            "extracted_date": "2025-03-21",
            "node_operator": "张三",
            "department": "采购部",
            "node_operation_type": "待处理",
            "quantity": "5"
        },
        {
            "extracted_date": "2025-03-21",
            "node_operator": "李四",
            "department": "人力资源部",
            "node_operation_type": "处理中",
            "quantity": "3"
        },
        {
            "extracted_date": "2025-03-21",
            "node_operator": "王五",
            "department": "财务部",
            "node_operation_type": "待处理",
            "quantity": "8"
        },
        {
            "extracted_date": "2025-03-21",
            "node_operator": "赵六",
            "department": "设备部",
            "node_operation_type": "已超时",
            "quantity": "2"
        },
        {
            "extracted_date": "2025-03-20",
            "node_operator": "钱七",
            "department": "综合管理部",
            "node_operation_type": "已完成",
            "quantity": "10"
        },
        {
            "extracted_date": "2025-03-20",
            "node_operator": "孙八",
            "department": "生产部",
            "node_operation_type": "待处理",
            "quantity": "6"
        },
        {
            "extracted_date": "2025-03-19",
            "node_operator": "周九",
            "department": "采购部",
            "node_operation_type": "处理中",
            "quantity": "4"
        }
    ]
    
    for item in sys_xiangxi_test_data:
        await SysXiangxi.create(**item)
    
    print(f"✓ 已插入 {len(sys_xiangxi_test_data)} 条 SysXiangxi 测试数据")
    
    print("\n✅ 所有测试数据导入完成！")


if __name__ == "__main__":
    # 设置 Tortoise ORM
    from tortoise import Tortoise
    from app.settings.config import settings
    
    async def run():
        try:
            # 初始化数据库连接（使用配置文件中的设置）
            await Tortoise.init(config=settings.TORTOISE_ORM)
            
            # 运行数据导入
            await init_lcoa_data()
            
            print("\n✅ 数据导入完成！")
            
        except Exception as e:
            print(f"\n❌ 导入失败：{str(e)}")
            import traceback
            traceback.print_exc()
        finally:
            # 关闭连接
            await Tortoise.close_connections()
    
    asyncio.run(run())

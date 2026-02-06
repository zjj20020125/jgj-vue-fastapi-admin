import asyncio
from tortoise import Tortoise
from app.models.project import Project
from datetime import datetime

async def init_db_and_create_test_data():
    # 初始化数据库连接
    await Tortoise.init(
        db_url='sqlite://database.db',
        modules={'models': ['app.models']}
    )
    
    # 生成数据库表结构
    await Tortoise.generate_schemas()
    print("数据库表结构已生成")
    
    # 创建测试项目数据
    test_projects = [
        {
            "project_name": "新能源汽车电池包项目",
            "product_name": "动力电池包总成",
            "product_image": "/images/battery_pack.jpg",
            "customer_name": "比亚迪汽车有限公司",
            "order_status": "已签约",
            "milestone_nodes": {
                "design_completed": "2024-03-15",
                "prototype_completed": "2024-06-30",
                "mass_production": "2024-12-01"
            },
            "planned_start_date": datetime(2024, 1, 1),
            "planned_end_date": datetime(2024, 12, 31),
            "actual_completion_date": None,
            "project_leader": "张工程师",
            "exception_type": "正常",
            "impact_duration": "无",
            "response_measures": "按计划推进"
        },
        {
            "project_name": "智能驾驶控制器开发",
            "product_name": "ADAS控制器",
            "product_image": "/images/adas_controller.jpg",
            "customer_name": "华为技术有限公司",
            "order_status": "技术洽谈中",
            "milestone_nodes": {
                "requirement_analysis": "2024-02-28",
                "design_phase": "2024-05-15",
                "testing_phase": "2024-09-30"
            },
            "planned_start_date": datetime(2024, 3, 1),
            "planned_end_date": datetime(2024, 10, 31),
            "actual_completion_date": None,
            "project_leader": "李经理",
            "exception_type": "延期风险",
            "impact_duration": "2周",
            "response_measures": "增加人员投入，优化开发流程"
        },
        {
            "project_name": "工业机器人关节模组",
            "product_name": "六轴机器人关节",
            "product_image": "/images/robot_joint.jpg",
            "customer_name": "埃斯顿自动化集团",
            "order_status": "已交付",
            "milestone_nodes": {
                "design_completed": "2023-08-20",
                "production_completed": "2023-11-15",
                "delivery_completed": "2023-12-20"
            },
            "planned_start_date": datetime(2023, 6, 1),
            "planned_end_date": datetime(2023, 12, 15),
            "actual_completion_date": datetime(2023, 12, 20),
            "project_leader": "王主管",
            "exception_type": "已完成",
            "impact_duration": "无",
            "response_measures": "项目顺利完成"
        }
    ]
    
    # 插入测试数据
    for project_data in test_projects:
        await Project.create(**project_data)
    
    print(f"已创建 {len(test_projects)} 个测试项目")
    
    # 查询验证
    projects = await Project.all()
    print(f"\n数据库中的项目列表:")
    for project in projects:
        print(f"- {project.project_name} ({project.customer_name}) - 状态: {project.exception_type}")
    
    await Tortoise.close_connections()

if __name__ == "__main__":
    asyncio.run(init_db_and_create_test_data())
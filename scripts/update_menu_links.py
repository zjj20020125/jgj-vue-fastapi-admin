#!/usr/bin/env python
"""
将数据库中的外部链接菜单更新为内部路由
"""
import asyncio
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.core.db import init_db
from app.models.system import Menu


async def update_menu_links():
    await init_db()
    
    # 更新项目管理菜单
    project_menu = await Menu.filter(path="http://172.16.33.192:3000/homepage").first()
    if project_menu:
        await project_menu.update(
            path="/integrated/project",
            component="/integrated"
        )
        print("✓ 更新项目管理菜单:", project_menu.name)
    
    # 更新NCR管理菜单
    ncr_menu = await Menu.filter(path="http://172.16.33.192:3000/ncr-enhanced").first()
    if ncr_menu:
        await ncr_menu.update(
            path="/integrated/ncr",
            component="/integrated"
        )
        print("✓ 更新NCR管理菜单:", ncr_menu.name)
    
    # 更新客户反馈菜单
    feedback_menu = await Menu.filter(path="http://172.16.33.192:3000/customer-feedback").first()
    if feedback_menu:
        await feedback_menu.update(
            path="/integrated/feedback",
            component="/integrated"
        )
        print("✓ 更新客户反馈菜单:", feedback_menu.name)
    
    print("\n菜单链接更新完成！")


if __name__ == "__main__":
    asyncio.run(update_menu_links())

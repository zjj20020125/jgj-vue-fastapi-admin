#!/usr/bin/env python
"""
直接使用SQL更新数据库中的菜单链接
"""
import pymysql
import os

def update_menu_links():
    # 数据库配置
    db_config = {
        'host': 'localhost',
        'user': 'root',
        'password': '123456',
        'database': 'fastapi_admin',
        'charset': 'utf8mb4'
    }
    
    try:
        # 连接数据库
        conn = pymysql.connect(**db_config)
        cursor = conn.cursor()
        
        # 更新项目管理菜单
        cursor.execute("""
            UPDATE sys_menu 
            SET path = '/integrated/project', component = '/integrated'
            WHERE path = 'http://172.16.33.192:3000/homepage'
        """)
        
        # 更新NCR管理菜单
        cursor.execute("""
            UPDATE sys_menu 
            SET path = '/integrated/ncr', component = '/integrated'
            WHERE path = 'http://172.16.33.192:3000/ncr-enhanced'
        """)
        
        # 更新客户反馈菜单
        cursor.execute("""
            UPDATE sys_menu 
            SET path = '/integrated/feedback', component = '/integrated'
            WHERE path = 'http://172.16.33.192:3000/customer-feedback'
        """)
        
        conn.commit()
        print("✓ 菜单链接更新完成！")
        
        # 显示更新结果
        cursor.execute("SELECT name, path FROM sys_menu WHERE path LIKE '/integrated/%'")
        results = cursor.fetchall()
        print("\n更新后的菜单:")
        for name, path in results:
            print(f"  - {name}: {path}")
            
    except Exception as e:
        print(f"✗ 更新失败: {e}")
        if conn:
            conn.rollback()
    finally:
        if conn:
            conn.close()

if __name__ == "__main__":
    update_menu_links()

import pymysql
import os

OLD_ROLES_TO_MERGE = [
    ('焊接操作工', 28),
    ('铆工', 10),
    ('数控操作工', 26),
    ('钳工', 29),
    ('打磨工', 32),
    ('其他操作工', 27),
    ('生产操作工', 34),
]

NEW_ROLE_NAME = '车间生产人员'

DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'zjj520111314',
    'database': 'fastapi_admin',
    'charset': 'utf8mb4',
}


def main():
    out = []
    conn = None
    try:
        conn = pymysql.connect(**DB_CONFIG)
        cursor = conn.cursor()

        # 1. 获取或创建新角色
        cursor.execute("SELECT id FROM role WHERE name = %s", (NEW_ROLE_NAME,))
        row = cursor.fetchone()
        if row:
            new_role_id = row[0]
            out.append(f'已存在角色: {NEW_ROLE_NAME} (ID:{new_role_id})')
        else:
            cursor.execute(
                "INSERT INTO role (name, `desc`, created_at, updated_at) VALUES (%s, %s, NOW(), NOW())",
                (NEW_ROLE_NAME, '车间生产人员')
            )
            new_role_id = cursor.lastrowid
            out.append(f'创建新角色: {NEW_ROLE_NAME} (ID:{new_role_id})')

        # 检查旧角色是否还存在（上次可能没删干净）
        existing_old_ids = []
        for old_role_name, old_role_id in OLD_ROLES_TO_MERGE:
            cursor.execute("SELECT id FROM role WHERE id = %s", (old_role_id,))
            if cursor.fetchone():
                existing_old_ids.append((old_role_name, old_role_id))
                out.append(f'旧角色存在: {old_role_name} (ID:{old_role_id})')
            else:
                out.append(f'旧角色已不存在: {old_role_name} (ID:{old_role_id})')

        # 2. 收集所有旧角色的菜单权限（去重）
        menu_id_set = set()
        for _, old_role_id in existing_old_ids:
            cursor.execute("SELECT menu_id FROM role_menu WHERE role_id = %s", (old_role_id,))
            for (menu_id,) in cursor.fetchall():
                menu_id_set.add(menu_id)
        out.append(f'共收集到 {len(menu_id_set)} 个菜单权限')

        # 3. 将菜单分配给新角色
        for menu_id in menu_id_set:
            cursor.execute(
                "INSERT IGNORE INTO role_menu (role_id, menu_id) VALUES (%s, %s)",
                (new_role_id, menu_id)
            )
        out.append(f'新角色分配 {len(menu_id_set)} 个菜单')

        # 4. 迁移用户（users_role 表，列名是 users_id）
        total_users_moved = 0
        for old_role_name, old_role_id in existing_old_ids:
            cursor.execute("SELECT users_id FROM users_role WHERE role_id = %s", (old_role_id,))
            user_ids = [row[0] for row in cursor.fetchall()]
            for user_id in user_ids:
                cursor.execute(
                    "INSERT IGNORE INTO users_role (users_id, role_id) VALUES (%s, %s)",
                    (user_id, new_role_id)
                )
                total_users_moved += 1
            out.append(f'从 "{old_role_name}"(ID:{old_role_id}) 迁移 {len(user_ids)} 个用户')

        # 5. 迁移管理员用户（user_role 表，列名是 user_id）
        for old_role_name, old_role_id in existing_old_ids:
            cursor.execute("SELECT user_id FROM user_role WHERE role_id = %s", (old_role_id,))
            user_ids = [row[0] for row in cursor.fetchall()]
            for user_id in user_ids:
                cursor.execute(
                    "INSERT IGNORE INTO user_role (user_id, role_id) VALUES (%s, %s)",
                    (user_id, new_role_id)
                )
                total_users_moved += 1
            if user_ids:
                out.append(f'从 "{old_role_name}"(ID:{old_role_id}) 迁移 {len(user_ids)} 个管理员用户')

        # 6. 删除旧角色的菜单关联
        for _, old_role_id in existing_old_ids:
            cursor.execute("DELETE FROM role_menu WHERE role_id = %s", (old_role_id,))

        # 7. 删除旧角色的用户关联
        for _, old_role_id in existing_old_ids:
            cursor.execute("DELETE FROM users_role WHERE role_id = %s", (old_role_id,))
            cursor.execute("DELETE FROM user_role WHERE role_id = %s", (old_role_id,))

        # 8. 删除旧角色
        for old_role_name, old_role_id in existing_old_ids:
            cursor.execute("DELETE FROM role WHERE id = %s", (old_role_id,))
            out.append(f'删除旧角色: {old_role_name} (ID:{old_role_id})')

        conn.commit()

        out.append(f'\n完成！共迁移 {total_users_moved} 个用户。')
        out.append(f'新角色 "{NEW_ROLE_NAME}" (ID:{new_role_id}) 共有 {len(menu_id_set)} 个菜单权限。')

        # 验证
        cursor.execute("SELECT COUNT(*) FROM role WHERE name = %s", (NEW_ROLE_NAME,))
        out.append(f'验证: 新角色存在={cursor.fetchone()[0] > 0}')
        cursor.execute("SELECT COUNT(*) FROM role_menu WHERE role_id = %s", (new_role_id,))
        out.append(f'验证: 新角色菜单数={cursor.fetchone()[0]}')
        cursor.execute("SELECT COUNT(*) FROM users_role WHERE role_id = %s", (new_role_id,))
        out.append(f'验证: 新角色用户数(users_role)={cursor.fetchone()[0]}')

        # 验证旧角色已删除
        for old_role_name, old_role_id in OLD_ROLES_TO_MERGE:
            cursor.execute("SELECT COUNT(*) FROM role WHERE id = %s", (old_role_id,))
            remaining = cursor.fetchone()[0]
            if remaining:
                out.append(f'警告: 旧角色 {old_role_name}(ID:{old_role_id}) 仍存在！')

    except Exception as e:
        out.append(f'错误: {e}')
        if conn:
            conn.rollback()
        import traceback
        out.append(traceback.format_exc())
    finally:
        if conn:
            conn.close()

    result_text = '\n'.join(out)
    print(result_text)
    script_dir = os.path.dirname(os.path.abspath(__file__))
    result_path = os.path.join(script_dir, 'merge_workshop_roles_result.txt')
    with open(result_path, 'w', encoding='utf-8') as f:
        f.write(result_text)


if __name__ == '__main__':
    main()

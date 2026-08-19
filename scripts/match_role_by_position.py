import pymysql

# 数据库配置
config = {
    'host': 'localhost',
    'port': 3306,
    'user': 'root',
    'password': 'zjj520111314',
    'database': 'fastapi_admin',
    'charset': 'utf8mb4'
}

# 职位关键词与角色的映射关系
position_role_mapping = {
    '管理员': ['管理员', '系统管理员', 'admin', 'IT管理员', '技术管理员', '成本管理员'],
    '超级管理员': ['超级管理员', 'admin', '系统管理员', 'root'],
    '总经理': ['总经理', '总', '总裁', 'CEO', '董事长', '总监'],
    '副总经理': ['副总', '副经理', '副总经理', '副总监', '助理总经理'],
    '主管': ['主管', '主任', '组长', '课长', 'head', 'team lead', '班长', '副班长'],
    '主办': ['主办', '专员', '职员', '科员', '助理', '干事', '业务员', '工艺主办', '质量主办'],
    '专务层级': ['专务', '顾问', '专家', '资深', '高级', '工程师'],
    '普通用户': ['员工', '职员', '工人', '技术员', '工程师', '焊工', '钳工', '铆工', '工艺员', '库管员', '检验员', '营销员', '操作工', '采购员', '会计员', '计划员']
}

def match_role_by_position(position):
    """根据职位名称匹配角色"""
    if not position:
        return '普通用户'
    
    position = str(position).strip().lower()
    
    # 按优先级匹配（从高到低）
    priority_order = ['超级管理员', '总经理', '副总经理', '专务层级', '管理员', '主管', '主办', '普通用户']
    
    for role in priority_order:
        for keyword in position_role_mapping[role]:
            if keyword.lower() in position:
                return role
    
    return '普通用户'

def main():
    conn = None
    try:
        conn = pymysql.connect(**config)
        cursor = conn.cursor()
        
        # 获取角色ID映射 (name -> id)
        cursor.execute("SELECT id, name FROM role")
        role_ids = {name: id for id, name in cursor.fetchall()}
        print("=== 角色ID映射 ===")
        for name, id in role_ids.items():
            print(f"  '{name}' -> ID: {id}")
        
        # 检查 '普通用户' 是否存在
        if '普通用户' not in role_ids:
            print("错误：'普通用户'角色不存在！")
            return
        
        default_role_id = role_ids['普通用户']
        print(f"\n默认角色ID: {default_role_id}")
        
        # 查看 position 字段的数据分布
        print("\n=== users 表中 position 字段的数据分布 ===")
        cursor.execute("SELECT position, COUNT(*) as count FROM users WHERE position IS NOT NULL GROUP BY position ORDER BY count DESC LIMIT 30")
        positions = cursor.fetchall()
        for pos, count in positions:
            print(f"  '{pos}': {count} 条")
        
        # 查询所有用户的 position
        cursor.execute("SELECT id, position FROM users WHERE position IS NOT NULL")
        users_data = cursor.fetchall()
        
        print(f"\n=== 根据 position 匹配角色 ===")
        matched_count = 0
        unmatched_count = 0
        role_distribution = {}
        
        for user_id, position in users_data:
            role = match_role_by_position(position)
            role_distribution[role] = role_distribution.get(role, 0) + 1
            
            if role != '普通用户':
                matched_count += 1
            else:
                unmatched_count += 1
        
        print(f"\n=== 角色匹配统计 ===")
        print(f"总记录数: {len(users_data)}")
        print(f"成功匹配到特定角色: {matched_count}")
        print(f"默认分配普通用户: {unmatched_count}")
        print("\n角色分布:")
        for role, count in role_distribution.items():
            percentage = (count / len(users_data)) * 100
            print(f"  {role}: {count} 条 ({percentage:.1f}%)")
        
        # 更新 users_role 表的关联关系
        print("\n=== 更新 users_role 关联表 ===")
        cursor.execute("DELETE FROM users_role")
        
        # 查询所有用户
        cursor.execute("SELECT id, position FROM users")
        all_users = cursor.fetchall()
        
        insert_data = []
        for user_id, position in all_users:
            role_name = match_role_by_position(position)
            role_id = role_ids.get(role_name, default_role_id)
            if role_id is None:
                role_id = default_role_id
            insert_data.append((user_id, role_id))
        
        cursor.executemany("INSERT INTO users_role (users_id, role_id) VALUES (%s, %s)", insert_data)
        conn.commit()
        
        print(f"成功更新 {len(insert_data)} 条关联记录")
        
        # 验证结果
        print("\n=== 验证结果 ===")
        cursor.execute("SELECT r.name, COUNT(*) as count FROM users_role ur JOIN role r ON ur.role_id = r.id GROUP BY r.name")
        result = cursor.fetchall()
        print("角色分配结果:")
        for name, count in result:
            print(f"  {name}: {count} 人")
        
    except Exception as e:
        print(f"发生错误: {str(e)}")
        if conn:
            conn.rollback()
    finally:
        if conn:
            conn.close()

if __name__ == '__main__':
    main()

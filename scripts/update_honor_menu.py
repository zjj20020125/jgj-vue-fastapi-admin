import pymysql

DB_CONFIG = {
    'host': 'localhost',
    'port': 3306,
    'user': 'root',
    'password': 'zjj520111314',
    'database': 'fastapi_admin',
    'charset': 'utf8mb4'
}

def update_menu():
    conn = pymysql.connect(**DB_CONFIG)
    try:
        cursor = conn.cursor()
        
        update_sql = """
        UPDATE menu 
        SET menu_type = %s, icon = %s, `order` = %s 
        WHERE id = %s
        """
        cursor.execute(update_sql, ('menu', 'material-symbols:trophy', 1, 209))
        conn.commit()
        
        print("✓ 菜单更新成功")
        
        cursor.execute('SELECT * FROM menu WHERE id = 209')
        row = cursor.fetchone()
        desc = cursor.description
        print("\n更新后的菜单ID 209数据:")
        for i in range(len(desc)):
            print(f'{desc[i][0]}: {row[i]}')
            
    except Exception as e:
        print(f"更新失败: {str(e)}")
        conn.rollback()
    finally:
        conn.close()

if __name__ == "__main__":
    update_menu()
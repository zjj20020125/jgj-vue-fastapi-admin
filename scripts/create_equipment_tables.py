import mysql.connector

def create_equipment_tables():
    conn = mysql.connector.connect(
        host="localhost",
        port=3306,
        user="root",
        password="zjj520111314",
        database="fastapi_admin",
        charset="utf8mb4"
    )
    
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS office_equipment (
                id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
                create_time DATETIME NOT NULL,
                update_time DATETIME NOT NULL,
                equipment_code VARCHAR(50) NOT NULL UNIQUE,
                equipment_name VARCHAR(100) NOT NULL,
                model VARCHAR(200),
                brand VARCHAR(50),
                purchase_date DATE,
                purchase_price DECIMAL(12,2),
                location VARCHAR(100),
                status VARCHAR(20) DEFAULT 'normal',
                keeper VARCHAR(50),
                keeper_job_number VARCHAR(20),
                dept_id INT,
                dept_name VARCHAR(100),
                supplier VARCHAR(100),
                warranty_end_date DATE,
                asset_number VARCHAR(50),
                remark VARCHAR(500),
                is_valid BOOLEAN DEFAULT 1
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
        """)
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS equipment_repair (
                id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
                create_time DATETIME NOT NULL,
                update_time DATETIME NOT NULL,
                equipment_id INT,
                equipment_code VARCHAR(50),
                equipment_name VARCHAR(100),
                applicant VARCHAR(50) NOT NULL,
                applicant_job_number VARCHAR(20),
                apply_date DATE,
                problem_description VARCHAR(500) NOT NULL,
                status VARCHAR(20) DEFAULT 'pending',
                repair_company VARCHAR(100),
                repair_cost DECIMAL(10,2),
                repair_date DATE,
                completion_date DATE,
                repair_result VARCHAR(500),
                remark VARCHAR(500),
                is_valid BOOLEAN DEFAULT 1
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
        """)
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS equipment_apply (
                id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
                create_time DATETIME NOT NULL,
                update_time DATETIME NOT NULL,
                apply_type VARCHAR(20) NOT NULL,
                equipment_name VARCHAR(100) NOT NULL,
                model VARCHAR(200),
                brand VARCHAR(50),
                quantity INT DEFAULT 1,
                applicant VARCHAR(50) NOT NULL,
                applicant_job_number VARCHAR(20),
                dept_id INT,
                dept_name VARCHAR(100),
                apply_date DATE,
                reason VARCHAR(500) NOT NULL,
                status VARCHAR(20) DEFAULT 'pending',
                approver VARCHAR(50),
                approve_date DATE,
                approve_comment VARCHAR(500),
                purchase_date DATE,
                purchase_price DECIMAL(12,2),
                supplier VARCHAR(100),
                issue_date DATE,
                equipment_id INT,
                remark VARCHAR(500),
                is_valid BOOLEAN DEFAULT 1
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
        """)
        
        conn.commit()
        print("设备管理表创建成功！")
        
    except Exception as e:
        print(f"创建表失败: {e}")
        conn.rollback()
        
    finally:
        cursor.close()
        conn.close()


if __name__ == "__main__":
    create_equipment_tables()

"""查询 menu 表中工艺/变更相关记录"""
import subprocess

mysql_bin = r"C:\Program Files\MySQL\MySQL Server 8.0\bin\mysql.exe"
sql = (
    "SELECT id, parent_id, name, path, component, menu_type, is_hidden, `order` "
    "FROM menu "
    "WHERE name LIKE '%工艺%' OR name LIKE '%变更%' OR path LIKE '%change%' OR path LIKE '%process-change%' "
    "ORDER BY parent_id, `order`;"
)
result = subprocess.run(
    [mysql_bin, "-h", "localhost", "-P", "3306", "-u", "root",
     "-pzjj520111314", "fastapi_admin", "--table", f"--execute={sql}"],
    capture_output=True, text=True
)
print("=== STDOUT ===")
print(result.stdout)
print("=== STDERR ===")
print(result.stderr)

# 项目数据导入指南

## 目录结构

```
imports/
├── projects/                 # 项目导入相关文件
│   ├── excel_files/         # 存放待导入的Excel/CSV文件
│   └── logs/                # 存放导入日志
├── scripts/                 # 导入脚本
│   └── import_projects_from_excel.py  # 项目数据导入脚本
└── README.md               # 本说明文档
```

## 使用方法

### 1. 准备数据文件

将要导入的项目数据保存为Excel（`.xlsx`, `.xls`) 或 CSV (`.csv`) 格式。文件应尽可能包含以下列：

| 列名 | 说明 | 是否必需 |
|------|------|----------|
| project_name | 项目名称 | 是 |
| product_name | 产品名称 | 是 |
| customer_name | 客户名称 | 是 |
| project_leader | 项目负责人 | 是 |
| planned_start_date | 计划开始时间 | 否 |
| planned_end_date | 计划结束时间 | 否 |
| status | 项目状态 | 否（映射到exception_type字段）|
| order_status | 订单情况 | 否 |
| actual_completion_date | 实际完成时间 | 否 |
| impact_duration | 影响周期 | 否 |
| response_measures | 应对措施 | 否 |
| product_image | 产品示意图 | 否 |
| milestone_nodes | 关键里程碑节点(JSON) | 否 |
| description | 项目描述 | 否 |

### 2. 将数据文件放入指定目录

将Excel或CSV文件复制到 `imports/projects/excel_files/` 目录下。

### 3. 运行导入脚本

在项目根目录下执行以下命令：

```bash
python imports/scripts/import_projects_from_excel.py
```

## 注意事项

1. 脚本会自动检查项目名称是否已存在，避免重复导入
2. 导入过程中会显示详细的进度和错误信息
3. 如需取消导入，请按 `Ctrl+C`

## 示例

示例数据文件 `project_template.csv` 已提供作为参考。
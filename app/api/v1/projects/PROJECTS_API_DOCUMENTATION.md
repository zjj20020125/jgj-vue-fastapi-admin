# Projects 模块 API 接口文档

## 概述

本文档描述了 `app/api/v1/projects/` 文件夹中的所有 API 接口，包括功能说明、请求参数和响应数据结构。

### 基础信息

- **基础路径**: `/api/v1/projects`
- **认证方式**: 所有接口均需要 Token 认证（通过 `DependAuth` 依赖）
- **数据表**: 主要基于 `projects` 表（项目信息主表）

---

## 数据模型

### Projects 表结构

```python
{
  "project_id": int,              # 项目 ID（主键）
  "project_serial_number": str,   # 项目编号
  "project_name": str,            # 项目名称
  "project_manager": str,         # 项目负责人
  "planned_start_date": date,     # 计划开始日期
  "planned_end_date": date,       # 计划结束日期
  "actual_end_date": datetime,    # 实际完成时间
  "project_status": str,          # 项目状态
  "created_at": datetime,         # 创建时间
  "updated_at": datetime          # 更新时间
}
```

---

## API 接口列表

### 1. 项目基础管理接口

#### 1.1 获取项目列表（分页）

**接口**: `GET /api/v1/projects/`

**功能**: 获取项目列表，支持分页和搜索

**请求参数**:
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| page | int | 否 | 页码，默认 1 |
| size | int | 否 | 每页数量，默认 10 |
| search | str | 否 | 搜索关键词（支持项目名称、项目经理、项目编号） |

**响应示例**:
```json
{
  "total": 100,
  "items": [
    {
      "project_id": 1,
      "project_serial_number": "P2024001",
      "project_name": "某项目",
      "project_manager": "张三",
      "planned_start_date": "2024-01-01",
      "planned_end_date": "2024-12-31",
      "actual_end_date": null,
      "project_status": "进行中",
      "created_at": "2024-01-01T00:00:00",
      "updated_at": "2024-01-01T00:00:00"
    }
  ]
}
```

---

#### 1.2 获取所有项目数据

**接口**: `GET /api/v1/projects/all`

**功能**: 获取所有项目数据（不分页）

**请求参数**: 无

**响应示例**:
```json
{
  "code": 200,
  "msg": "获取所有项目数据成功",
  "data": {
    "total": 50,
    "items": [
      {
        "project_id": 1,
        "project_serial_number": "P2024001",
        "project_name": "某项目",
        "project_manager": "张三",
        "planned_start_date": "2024-01-01",
        "planned_end_date": "2024-12-31",
        "actual_end_date": null,
        "project_status": "进行中",
        "created_at": "2024-01-01T00:00:00",
        "updated_at": "2024-01-01T00:00:00"
      }
    ]
  }
}
```

---

#### 1.3 获取单个项目详情

**接口**: `GET /api/v1/projects/{project_id}`

**功能**: 获取指定项目的详细信息

**请求参数**:
| 参数 | 类型 | 位置 | 必填 | 说明 |
|------|------|------|------|------|
| project_id | int | path | 是 | 项目 ID |

**响应示例**:
```json
{
  "project_id": 1,
  "project_serial_number": "P2024001",
  "project_name": "某项目",
  "project_manager": "张三",
  "planned_start_date": "2024-01-01",
  "planned_end_date": "2024-12-31",
  "actual_end_date": null,
  "project_status": "进行中",
  "created_at": "2024-01-01T00:00:00",
  "updated_at": "2024-01-01T00:00:00"
}
```

---

#### 1.4 创建项目

**接口**: `POST /api/v1/projects/`

**功能**: 创建新项目

**请求体**:
```json
{
  "project_name": "新项目名称",
  "product_name": "产品名称",
  "customer_name": "客户名称",
  "project_leader": "项目负责人",
  "planned_start_date": "2024-01-01",
  "planned_end_date": "2024-12-31",
  "project_status": "未开始"
}
```

**响应示例**:
```json
{
  "project_id": 2,
  "project_name": "新项目名称",
  "project_leader": "李四",
  "planned_start_date": "2024-01-01",
  "planned_end_date": "2024-12-31",
  "created_at": "2024-01-01T00:00:00",
  "updated_at": "2024-01-01T00:00:00"
}
```

---

#### 1.5 更新项目

**接口**: `PUT /api/v1/projects/{project_id}`

**功能**: 更新指定项目的信息

**请求参数**:
| 参数 | 类型 | 位置 | 必填 | 说明 |
|------|------|------|------|------|
| project_id | int | path | 是 | 项目 ID |

**请求体** (所有字段可选):
```json
{
  "project_name": "更新后的项目名称",
  "project_status": "进行中",
  "actual_end_date": "2024-12-31"
}
```

**响应示例**:
```json
{
  "project_id": 1,
  "project_name": "更新后的项目名称",
  "project_status": "进行中",
  "updated_at": "2024-06-01T00:00:00"
}
```

---

#### 1.6 删除项目

**接口**: `DELETE /api/v1/projects/{project_id}`

**功能**: 删除指定项目

**请求参数**:
| 参数 | 类型 | 位置 | 必填 | 说明 |
|------|------|------|------|------|
| project_id | int | path | 是 | 项目 ID |

**响应示例**:
```json
{
  "message": "删除成功"
}
```

---

### 2. 项目统计接口

#### 2.1 获取项目统计数据

**接口**: `GET /api/v1/projects/stats`

**功能**: 获取项目整体统计数据（用于首页概览）

**请求参数**: 无

**响应示例**:
```json
{
  "code": 200,
  "msg": "获取项目统计成功",
  "data": {
    "total_projects": 100,      // 总项目数
    "unstarted_projects": 20,   // 未开始项目数
    "ongoing_projects": 50,     // 进行中项目数
    "completed_projects": 30    // 已结项项目数
  }
}
```

**状态判断逻辑**:
- 优先使用 `project_status` 字段匹配
- 无状态字段时，根据计划开始日期和实际结束日期判断

---

#### 2.2 获取简化项目统计

**接口**: `GET /api/v1/projects/stats/simple`

**功能**: 获取简化的项目统计数据

**请求参数**: 无

**响应示例**:
```json
{
  "code": 200,
  "msg": "获取简化统计成功",
  "data": {
    "total": 100,       // 总项目数
    "active": 60,       // 活跃项目数（进行中）
    "inactive": 40      // 非活跃项目数
  }
}
```

---

#### 2.3 获取项目详细数据（带分类）

**接口**: `GET /api/v1/projects/detail`

**功能**: 获取项目详细数据并自动分类

**请求参数**:
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| page | int | 否 | 页码，默认 1 |
| limit | int | 否 | 每页数量，默认 10，最大 100 |

**响应示例**:
```json
{
  "code": 200,
  "msg": "获取项目详情成功",
  "data": {
    "total": 100,
    "page": 1,
    "limit": 10,
    "items": [
      {
        "project_id": 1,
        "project_serial_number": "P2024001",
        "project_name": "某项目",
        "project_manager": "张三",
        "planned_start_date": "2024-01-01",
        "planned_end_date": "2024-12-31",
        "actual_end_date": null,
        "project_status": "进行中",
        "category": "进行中",  // 自动分类：未开始/进行中/已结项/未知
        "created_at": "2024-01-01T00:00:00",
        "updated_at": "2024-01-01T00:00:00"
      }
    ],
    "categories": {
      "未开始": 20,
      "进行中": 50,
      "已结项": 29,
      "未知": 1
    }
  }
}
```

---

#### 2.4 获取项目分类统计

**接口**: `GET /api/v1/projects/category/stats`

**功能**: 获取项目分类统计数据

**请求参数**: 无

**响应示例**:
```json
{
  "code": 200,
  "msg": "获取项目分类统计成功",
  "data": {
    "total_projects": 100,
    "not_started_projects": 20,
    "ongoing_projects": 50,
    "completed_projects": 30
  }
}
```

---

#### 2.5 获取项目状态分布（扇形图）

**接口**: `GET /api/v1/projects/status/stats`

**功能**: 获取项目状态分布数据（用于扇形图展示）

**请求参数**: 无

**响应示例**:
```json
{
  "code": 200,
  "msg": "获取项目状态分布成功",
  "data": [
    {"name": "进行中", "value": 50},
    {"name": "未开始", "value": 20},
    {"name": "已结项", "value": 30}
  ]
}
```

---

### 3. 图表统计接口

#### 3.1 获取图表统计数据

**接口**: `GET /api/v1/projects/chart/stats`

**功能**: 获取图表统计数据（项目来源柱状图、项目经理负载横向图）

**请求参数**: 无

**响应示例**:
```json
{
  "code": 200,
  "msg": "获取图表统计成功",
  "data": {
    "source_bar": [
      {"name": "产品 A", "value": 30},
      {"name": "产品 B", "value": 25},
      {"name": "产品 C", "value": 20}
    ],
    "load_bar": [
      {"name": "张三", "value": 15},
      {"name": "李四", "value": 12},
      {"name": "王五", "value": 10}
    ]
  }
}
```

---

#### 3.2 获取项目经理负载统计

**接口**: `GET /api/v1/projects/manager/load/stats`

**功能**: 获取项目经理负责的项目数量统计（从 project_tasks 表查询）

**请求参数**: 无

**响应示例**:
```json
{
  "code": 200,
  "msg": "获取项目经理负载统计成功",
  "data": [
    {
      "name": "张三",
      "value": 15,
      "projects": ["项目 A", "项目 B", "项目 C"]
    },
    {
      "name": "李四",
      "value": 12,
      "projects": ["项目 D", "项目 E"]
    }
  ]
}
```

---

### 4. 任务管理接口

#### 4.1 获取任务统计数据

**接口**: `GET /api/v1/projects/task/stats`

**功能**: 获取任务统计数据（里程碑任务、子任务等）

**请求参数**: 无

**响应示例**:
```json
{
  "code": 200,
  "msg": "获取任务统计成功",
  "data": {
    "total_milestones": 400,      // 里程碑任务总数
    "completed_milestones": 120,  // 已完成里程碑数
    "total_subtasks": 1500,       // 子任务总数
    "accepted_subtasks": 900,     // 已验收子任务数
    "completed_tasks": 900        // 已验收任务数
  }
}
```

**注意**: 当前使用 projects 表模拟任务数据，每个项目平均估算为 4 个里程碑任务和 15 个子任务。

---

#### 4.2 获取任务列表

**接口**: `GET /api/v1/projects/tasks`

**功能**: 获取任务列表（分页）

**请求参数**:
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| page | int | 否 | 页码，默认 1 |
| limit | int | 否 | 每页数量，默认 10，最大 100 |

**响应示例**:
```json
{
  "code": 200,
  "msg": "获取任务列表成功",
  "data": {
    "total": 1500,
    "page": 1,
    "limit": 10,
    "items": [
      {
        "task_id": 1,
        "task_name": "某项目",
        "task_type": "milestone",
        "task_status": "进行中",
        "owner_name": "张三",
        "planned_start_date": "2024-01-01",
        "planned_end_date": "2024-12-31"
      }
    ]
  }
}
```

---

#### 4.3 获取任务甘特图数据

**接口**: `GET /api/v1/projects/task/gantt`

**功能**: 获取任务甘特图数据

**请求参数**:
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| project_name | str | 否 | 项目名称（支持模糊搜索） |

**响应示例**:
```json
{
  "code": 200,
  "msg": "获取甘特图数据成功",
  "data": [
    {
      "task_name": "某项目 - P2024001",
      "project_name": "某项目",
      "planned_start_date": "2024-01-01",
      "planned_end_date": "2024-12-31"
    }
  ]
}
```

---

#### 4.4 根据项目状态获取任务数据

**接口**: `GET /api/v1/projects/tasks/by-status/{status}`

**功能**: 根据项目状态筛选并获取项目任务数据

**请求参数**:
| 参数 | 类型 | 位置 | 必填 | 说明 |
|------|------|------|------|------|
| status | str | path | 是 | 项目状态（如：进行中、未开始、已结项） |

**响应示例**:
```json
{
  "code": 200,
  "msg": "获取进行中的项目数据成功",
  "data": [
    {
      "project_id": 1,
      "project_name": "某项目",
      "project_manager": "张三",
      "project_status": "进行中",
      "planned_start_date": "2024-01-01",
      "planned_end_date": "2024-12-31",
      "planned_end_date": "2024-12-31"
    }
  ]
}
```

---

#### 4.5 获取异常子任务负责人统计

**接口**: `GET /api/v1/projects/abnormal-task-owner-stats`

**功能**: 获取异常子任务负责人统计数据（用于图表展示）

**请求参数**: 无

**响应示例**:
```json
{
  "code": 200,
  "msg": "获取异常任务统计成功",
  "data": [
    {"owner_name": "张三", "first_abnormal_count": 5},
    {"owner_name": "李四", "first_abnormal_count": 3},
    {"owner_name": "王五", "first_abnormal_count": 2}
  ]
}
```

**说明**: 统计各负责人负责的延期任务数量（计划结束日期早于今天但实际结束日期为空的任务）。

---

#### 4.6 获取指定负责人异常任务详情

**接口**: `GET /api/v1/projects/owner-abnormal-tasks/{owner}`

**功能**: 获取特定负责人的所有异常任务详情

**请求参数**:
| 参数 | 类型 | 位置 | 必填 | 说明 |
|------|------|------|------|------|
| owner | str | path | 是 | 负责人姓名 |
| page | int | query | 否 | 页码，默认 1 |
| limit | int | query | 否 | 每页数量，默认 10，最大 100 |

**响应示例**:
```json
{
  "code": 200,
  "msg": "获取负责人张三的异常任务成功",
  "data": {
    "owner": "张三",
    "total": 5,
    "page": 1,
    "limit": 10,
    "items": []
  }
}
```

---

### 5. 数据导入导出接口

#### 5.1 导出项目数据

**接口**: `POST /api/v1/projects/export`

**功能**: 导出项目数据为 Excel 文件

**请求参数**:
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| project_ids | List[int] | 否 | 项目 ID 列表，为空时导出所有项目 |

**响应**: Excel 文件（application/vnd.openxmlformats-officedocument.spreadsheetml.sheet）

**文件名格式**: `项目数据_YYYYMMDD_HHMMSS.xlsx`

**Excel 列头**:
- 项目序号
- 项目名称
- 项目经理
- 计划开始日期
- 计划结束日期
- 实际结束日期
- 项目状态
- 创建时间
- 更新时间

---

#### 5.2 导入项目数据

**接口**: `POST /api/v1/projects/import`

**功能**: 从 Excel 文件导入项目数据

**请求参数** (FormData):
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| file | UploadFile | 是 | Excel 文件 |
| overwrite | bool | 否 | 是否覆盖现有数据，默认 false |

**响应示例**:
```json
{
  "code": 200,
  "msg": "导入项目数据成功",
  "data": {
    "imported_count": 50,
    "skipped_count": 0,
    "error_count": 0
  }
}
```

---

#### 5.3 批量删除项目

**接口**: `POST /api/v1/projects/batch-delete`

**功能**: 批量删除多个项目

**请求参数**:
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| project_ids | List[int] | 是 | 项目 ID 列表 |

**响应示例**:
```json
{
  "code": 200,
  "msg": "成功删除 10 个项目",
  "data": {
    "deleted_projects": 10,
    "deleted_tasks_total": 0
  }
}
```

**注意**: 当前仅删除项目数据，相关任务数据的删除功能待实现（TODO）。

---

## 错误响应

所有接口在发生错误时返回统一的错误格式：

```json
{
  "detail": "错误描述信息"
}
```

**常见错误码**:
- `404`: 资源不存在（如项目不存在）
- `400`: 请求参数错误
- `500`: 服务器内部错误
- `401`: 未授权（Token 无效或过期）

---

## 状态判断规则

项目状态自动判断逻辑（当 `project_status` 字段为空时使用）：

1. **未开始**: `planned_start_date > 今天`
2. **已结项**: `actual_end_date` 不为空
3. **进行中**: 其他情况

状态字段匹配规则（不区分大小写）：
- **未开始**: `['未开始', 'not started', '未启动']`
- **进行中**: `['进行中', 'in progress', '执行中', '进行']`
- **已结项**: `['已结项', 'completed', '完成', '已完工']`

---

## 注意事项

1. **认证要求**: 所有接口都需要通过 `DependAuth` 进行身份验证
2. **临时实现**: 部分任务相关接口当前使用 projects 表模拟数据，后续将实现独立的 task 表
3. **批量删除**: 批量删除时不会级联删除相关任务数据（待实现）
4. **文件导入**: Excel 文件格式需与模板一致
5. **分页限制**: `limit` 参数最大值为 100

---

## 接口调用示例

### 使用 curl 调用

```bash
# 获取项目列表
curl -X GET "http://localhost:8000/api/v1/projects/?page=1&size=10" \
  -H "Authorization: Bearer YOUR_TOKEN"

# 创建项目
curl -X POST "http://localhost:8000/api/v1/projects/" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "project_name": "新项目",
    "project_leader": "张三",
    "planned_start_date": "2024-01-01",
    "planned_end_date": "2024-12-31"
  }'

# 获取项目统计
curl -X GET "http://localhost:8000/api/v1/projects/stats" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

---

## 更新日志

- **v1.0**: 初始版本，包含所有基础 CRUD 接口和统计接口
- **v1.1**: 添加高级统计功能（甘特图、状态分布、分类统计等）
- **v1.2**: 添加数据导入导出功能

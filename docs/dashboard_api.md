# 项目总览 Dashboard API 接口文档

## 接口列表

### 1. 获取项目统计概览
**接口**: `GET /v1/projects/dashboard/stats`

**功能**: 获取项目和任务的总体统计数据

**返回数据**:
```json
{
  "total_projects": 150,        // 项目总数
  "total_tasks": 1200,          // 任务总数
  "completed_tasks": 800,       // 完成任务数
  "delayed_tasks": 50,          // 延期任务数
  "abnormal_tasks": 30,         // 异常任务数
  "completion_rate": 66.7,      // 完成率（百分比）
  "avg_progress": 75.5          // 平均进度（百分比）
}
```

**数据来源**:
- `project_main` 表：项目总数
- `project_tasks` 表：任务统计

---

### 2. 获取任务状态分布
**接口**: `GET /v1/projects/dashboard/task-status`

**功能**: 获取任务按状态分类的统计数据

**返回数据**:
```json
[
  { "status": "进行中", "count": 500 },
  { "status": "已完成", "count": 400 },
  { "status": "未开始", "count": 200 },
  { "status": "延期", "count": 50 },
  { "status": "异常", "count": 30 }
]
```

**数据来源**:
- `project_tasks` 表：按 task_status 分组统计

---

### 3. 获取项目分类统计
**接口**: `GET /v1/projects/dashboard/project-category-stats`

**功能**: 获取项目按状态分类的统计数据

**返回数据**:
```json
{
  "total_projects": 150,
  "not_started_projects": 30,
  "ongoing_projects": 80,
  "completed_projects": 40
}
```

**数据来源**:
- `project_main` 表：项目总数
- `projects` 表：按 project_status 分类统计

---

### 4. 获取项目经理负载统计
**接口**: `GET /v1/projects/dashboard/manager-load`

**功能**: 获取项目经理负责项目数量的排名

**返回数据**:
```json
[
  { "manager_name": "张三", "project_count": 15 },
  { "manager_name": "李四", "project_count": 12 },
  { "manager_name": "王五", "project_count": 10 },
  { "manager_name": "赵六", "project_count": 8 },
  { "manager_name": "钱七", "project_count": 6 }
]
```

**数据来源**:
- `projects` 表：按 project_manager 分组统计

---

### 5. 获取客户项目分布
**接口**: `GET /v1/projects/dashboard/customer-distribution`

**功能**: 获取客户的项目数量分布

**返回数据**:
```json
[
  { "customer_name": "客户 A", "project_count": 20 },
  { "customer_name": "客户 B", "project_count": 15 },
  { "customer_name": "客户 C", "project_count": 12 },
  { "customer_name": "客户 D", "project_count": 10 },
  { "customer_name": "客户 E", "project_count": 8 }
]
```

**数据来源**:
- `project` 表：按 customer_name 分组统计

---

### 6. 获取项目列表
**接口**: `GET /v1/projects/dashboard/project-list`

**参数**:
- `page`: 页码（默认 1）
- `size`: 每页数量（默认 20）

**返回数据**:
```json
{
  "items": [
    {
      "id": 1,
      "project_name": "项目 A",
      "project_manager": "张三",
      "project_number": "P2024001",
      "task_count": 50,
      "completion_rate": 80.5,
      "project_status": "进行中",
      "estimated_start_date": "2024-01-01",
      "estimated_completion_date": "2024-12-31",
      "created_at": "2024-01-01T00:00:00"
    }
  ],
  "total": 150,
  "page": 1,
  "size": 20
}
```

**数据来源**:
- `project_main` 表：项目基本信息
- `project_tasks` 表：任务统计
- `projects` 表：项目状态

---

### 7. 获取风险任务列表
**接口**: `GET /v1/projects/dashboard/risk-tasks`

**参数**:
- `limit`: 返回数量限制（默认 20）

**返回数据**:
```json
[
  {
    "id": 1001,
    "project_name": "项目 A",
    "task_name": "任务 1",
    "task_status": "异常",
    "task_owner": "张三",
    "progress": 60.0,
    "planned_end_date": "2024-06-01",
    "actual_end_date": null
  }
]
```

**数据来源**:
- `project_tasks` 表：筛选 task_status 为异常或延期的任务

---

## 数据表关系

### 主要数据表
1. **project_main** - 项目主表
   - 存储项目基本信息
   - 字段：project_name, project_manager, project_number 等

2. **projects** - 项目信息表
   - 存储项目状态信息
   - 字段：project_name, project_status, project_manager 等

3. **project_tasks** - 项目任务表
   - 存储任务详细信息
   - 字段：project_name, task_name, task_status, task_owner, progress 等

4. **project** - 项目信息表（旧版）
   - 存储客户信息
   - 字段：project_name, customer_name 等

### 表关联关系
- `project_main.project_name` = `projects.project_name`
- `project_main.project_name` = `project_tasks.project_name`
- `projects.project_name` = `project.project_name`

---

## 前端调用示例

### Vue 3 Composition API
```javascript
import { ref, onMounted } from 'vue'
import projectApi from '@/api/project'

const stats = ref({})

async function loadStats() {
  const response = await projectApi.getDashboardStats()
  stats.value = response.data
}

onMounted(() => {
  loadStats()
})
```

### API 接口文件
```javascript
// web/src/api/project.js
export const projectApi = {
  getDashboardStats: () => request.get('/projects/dashboard/stats'),
  getTaskStatusDistribution: () => request.get('/projects/dashboard/task-status'),
  getProjectCategoryStats: () => request.get('/projects/dashboard/project-category-stats'),
  getManagerLoadStats: () => request.get('/projects/dashboard/manager-load'),
  getCustomerDistribution: () => request.get('/projects/dashboard/customer-distribution'),
  getProjectList: (params) => request.get('/projects/dashboard/project-list', { params }),
  getRiskTasks: (limit) => request.get('/projects/dashboard/risk-tasks', { params: { limit } }),
}
```

---

## 测试方法

### 1. 使用测试脚本
```bash
cd d:\desktop\ruoyi-python\vue-fastapi-admin
python test_dashboard_api.py
```

### 2. 使用 Postman 或类似工具
- 导入 API 接口
- 设置认证 token
- 发送 GET 请求测试

### 3. 前端调试
- 打开浏览器开发者工具
- 查看 Network 标签
- 检查 API 请求和响应

---

## 注意事项

1. **数据一致性**
   - 确保 project_main、projects、project_tasks 表中的 project_name 一致
   - 定期同步和清理数据

2. **性能优化**
   - 大数据量时考虑添加索引
   - 使用缓存减少数据库查询
   - 分页查询避免一次性加载过多数据

3. **错误处理**
   - 前端需要处理 API 请求失败的情况
   - 后端需要返回友好的错误信息

4. **数据安全**
   - 确保 API 接口有适当的认证和授权
   - 敏感数据需要脱敏处理

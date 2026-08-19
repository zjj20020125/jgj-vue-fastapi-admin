# 项目总览 Dashboard 数据流图

## 前端组件结构

```
dashboard/index.vue (项目总览页面)
├── 统计卡片区域 (stats-grid)
│   ├── 项目总数卡片
│   ├── 进行中项目卡片
│   ├── 任务总数卡片
│   ├── 任务完成率卡片
│   ├── 异常任务卡片
│   └── 延期任务卡片
├── 图表区域 (chart-section)
│   ├── 项目状态分布图表
│   ├── 任务状态分布图表
│   ├── 项目经理负载图表
│   └── 客户项目分布图表
└── 数据表格区域 (section-row)
    ├── 项目列表表格
    └── 风险预警列表
```

## 数据流图

```
┌─────────────────────────────────────────────────────────────┐
│                     前端 Vue 组件                              │
│  dashboard/index.vue                                        │
│                                                              │
│  onMounted()                                                │
│  ├─ getDashboardStats()                                     │
│  ├─ getProjectCategoryStats()                               │
│  ├─ getTaskStatusDistribution()                             │
│  ├─ getManagerLoad()                                        │
│  ├─ getCustomerDistribution()                               │
│  ├─ loadProjects()                                          │
│  └─ getRiskTasks()                                          │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│                    前端 API 层                                │
│  web/src/api/project.js                                     │
│                                                              │
│  projectApi.getDashboardStats()                             │
│  projectApi.getProjectCategoryStats()                       │
│  projectApi.getTaskStatusDistribution()                     │
│  projectApi.getManagerLoadStats()                           │
│  projectApi.getCustomerDistribution()                       │
│  projectApi.getProjectList()                                │
│  projectApi.getRiskTasks()                                  │
└─────────────────────────────────────────────────────────────┘
                          ↓ HTTP Request
┌─────────────────────────────────────────────────────────────┐
│                    后端 FastAPI                              │
│  app/api/v1/projects/dashboard.py                           │
│                                                              │
│  GET /v1/projects/dashboard/stats                           │
│  GET /v1/projects/dashboard/project-category-stats          │
│  GET /v1/projects/dashboard/task-status                     │
│  GET /v1/projects/dashboard/manager-load                    │
│  GET /v1/projects/dashboard/customer-distribution           │
│  GET /v1/projects/dashboard/project-list                    │
│  GET /v1/projects/dashboard/risk-tasks                      │
└─────────────────────────────────────────────────────────────┘
                          ↓ Tortoise ORM
┌─────────────────────────────────────────────────────────────┐
│                      数据库表                                │
│                                                              │
│  project_main                                               │
│  ├─ id, project_name, project_manager                       │
│  ├─ project_number, estimated_start_date                    │
│  └─ estimated_completion_date, created_at                   │
│                                                              │
│  projects                                                   │
│  ├─ project_id, project_serial_number, project_name         │
│  ├─ project_manager, project_status                         │
│  └─ planned_start_date, planned_end_date                    │
│                                                              │
│  project_tasks                                              │
│  ├─ task_id, project_id, project_name                       │
│  ├─ task_name, task_status, task_owner                      │
│  ├─ progress, planned_start_date, planned_end_date          │
│  └─ actual_start_date, actual_end_date                      │
│                                                              │
│  project                                                    │
│  ├─ project_name, customer_name, product_name               │
│  ├─ project_leader, user_id, dept_id                        │
│  └─ planned_start_date, planned_end_date                    │
└─────────────────────────────────────────────────────────────┘
```

## API 调用时序图

```
前端组件          前端 API          后端路由          数据库
   |                 |                 |                 |
   | onMounted()     |                 |                 |
   |---------------->|                 |                 |
   |                 |                 |                 |
   | getDashboardStats()               |                 |
   |---------------->| GET /stats      |                 |
   |                 |---------------->|                 |
   |                 |                 | SELECT COUNT()  |
   |                 |                 |---------------->|
   |                 |                 |<----------------|
   |                 |<----------------|                 |
   |<----------------|                 |                 |
   |                 |                 |                 |
   | getProjectCategoryStats()         |                 |
   |---------------->| GET /project-   |                 |
   |                 | category-stats  |                 |
   |                 |---------------->|                 |
   |                 |                 | SELECT GROUP BY |
   |                 |                 |---------------->|
   |                 |                 |<----------------|
   |                 |<----------------|                 |
   |<----------------|                 |                 |
   |                 |                 |                 |
   | getTaskStatusDistribution()       |                 |
   |---------------->| GET /task-status|                 |
   |                 |---------------->|                 |
   |                 |                 | SELECT GROUP BY |
   |                 |                 |---------------->|
   |                 |                 |<----------------|
   |                 |<----------------|                 |
   |<----------------|                 |                 |
   |                 |                 |                 |
   | ... (其他 API 调用类似)             |                 |
   |                 |                 |                 |
```

## 数据映射关系

### 1. 统计卡片数据
```javascript
前端展示              后端字段              数据来源
────────────────────────────────────────────────────
项目总数      ←  total_projects      ←  ProjectMain.count()
进行中项目    ←  ongoing_projects    ←  Projects.filter(进行中).count()
任务总数      ←  total_tasks         ←  ProjectTasks.count()
任务完成率    ←  completion_rate     ←  completed/total * 100
异常任务      ←  abnormal_tasks      ←  ProjectTasks.filter(异常).count()
延期任务      ←  delayed_tasks       ←  ProjectTasks.filter(延期).count()
```

### 2. 项目状态分布
```javascript
前端展示              后端字段              数据来源
────────────────────────────────────────────────────
进行中        ←  ongoing_projects    ←  Projects.filter(进行中)
已结项        ←  completed_projects  ←  Projects.filter(已结项)
未开始        ←  not_started_projects ← Projects.filter(未开始)
```

### 3. 任务状态分布
```javascript
前端展示              后端字段              数据来源
────────────────────────────────────────────────────
状态 1        ←  status, count       ←  ProjectTasks.group_by(task_status)
状态 2        ←  status, count       ←  ProjectTasks.group_by(task_status)
...
```

### 4. 项目经理负载
```javascript
前端展示              后端字段              数据来源
────────────────────────────────────────────────────
经理姓名      ←  manager_name        ←  Projects.project_manager
项目数量      ←  project_count       ←  Projects.count() group by manager
```

### 5. 客户分布
```javascript
前端展示              后端字段              数据来源
────────────────────────────────────────────────────
客户名称      ←  customer_name       ←  Project.customer_name
项目数量      ←  project_count       ←  Project.count() group by customer
```

### 6. 项目列表
```javascript
前端展示              后端字段              数据来源
────────────────────────────────────────────────────
项目名称      ←  project_name        ←  ProjectMain.project_name
项目经理      ←  project_manager     ←  ProjectMain.project_manager
任务数        ←  task_count          ←  ProjectTasks.count()
完成率        ←  completion_rate     ←  completed/total * 100
项目状态      ←  project_status      ←  Projects.project_status
```

### 7. 风险预警
```javascript
前端展示              后端字段              数据来源
────────────────────────────────────────────────────
任务状态      ←  task_status         ←  ProjectTasks.task_status
项目名称      ←  project_name        ←  ProjectTasks.project_name
任务名称      ←  task_name           ←  ProjectTasks.task_name
负责人        ←  task_owner          ←  ProjectTasks.task_owner
进度          ←  progress            ←  ProjectTasks.progress
```

## 数据更新流程

```
数据库变更
    ↓
后端 API 重新查询
    ↓
前端 API 获取新数据
    ↓
Vue 响应式更新
    ↓
界面重新渲染
```

## 性能优化建议

### 后端优化
1. **添加索引**
   ```sql
   CREATE INDEX idx_project_name ON project_tasks(project_name);
   CREATE INDEX idx_task_status ON project_tasks(task_status);
   CREATE INDEX idx_project_status ON projects(project_status);
   ```

2. **使用缓存**
   ```python
   from fastapi_cache import cache
   
   @cache(expire=60)  # 缓存 60 秒
   @router.get("/stats")
   async def get_project_stats():
       # ...
   ```

3. **批量查询**
   ```python
   # 使用 annotate 和 group_by 代替多次 filter
   stats = await ProjectTasks.annotate(
       count=Count('task_status')
   ).group_by('task_status')
   ```

### 前端优化
1. **防抖处理** - 避免频繁请求
2. **数据缓存** - 使用 Pinia 缓存数据
3. **懒加载** - 按需加载数据
4. **虚拟滚动** - 大数据列表优化

## 错误处理

### 后端
```python
try:
    # 查询逻辑
    result = await Model.all()
    return result
except Exception as e:
    raise HTTPException(status_code=500, detail=str(e))
```

### 前端
```javascript
try {
  const response = await projectApi.getDashboardStats()
  stats.value = response.data
} catch (error) {
  console.error('获取统计数据失败:', error)
  ElMessage.error('加载数据失败')
}
```

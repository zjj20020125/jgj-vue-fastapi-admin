# LCOA系统API接口说明

## 概述

本项目已集成LCOA（联诚结构件OA）系统的完整 API接口，包括：
- **4个数据表模型**：Lcoa、SysNodeal、SysClub、SysXiangxi
- **8个核心 API接口**：数据统计、查询、最新数据获取等
- **前端调用模块**：完整的 JavaScript API 封装

## 文件位置

### 后端文件
```
app/
├── models/lcoa.py              # 数据模型定义
├── schemas/lcoa.py             # Pydantic Schema
└── api/v1/lcoa.py              # API 路由控制器
```

### 前端文件
```
web/
└── src/
    └── api/lcoa.js             # API 调用封装
```

### 数据初始化脚本
```
scripts/
└── init_lcoa_data.py           # 测试数据导入脚本
```

## API接口列表

所有接口都需要认证授权，访问路径为：`/api/v1/lcoa/*`

### 1. LCOA 数据表接口

#### 1.1 获取LCOA 数据总量
```http
GET /api/v1/lcoa/lcoa/count
```
**响应示例：**
```json
{
  "code": 200,
  "message": "操作成功",
  "data": {
    "total": 1500
  }
}
```

#### 1.2 获取所有 LCOA 数据
```http
GET /api/v1/lcoa/lcoa
```
**响应示例：**
```json
{
  "code": 200,
  "message": "操作成功",
  "data": [
    {
      "id": 1,
      "extracted_date": "2025-03-21",
      "process_id": "P001",
      "process_title": "采购申请流程",
      ...
    }
  ]
}
```

### 2. SysNodeal（未处理流程）接口

#### 2.1 获取未处理流程总量
```http
GET /api/v1/lcoa/sys_nodeal/count
```

#### 2.2 获取所有未处理流程数据
```http
GET /api/v1/lcoa/sys_nodeal
```

### 3. SysClub（部门人员分布）接口

#### 3.1 获取部门最新日期
```http
GET /api/v1/lcoa/sys_club/latest_date
```
**响应示例：**
```json
{
  "code": 200,
  "message": "操作成功",
  "data": {
    "latest_date": "03 月 21 日"
  }
}
```

#### 3.2 获取最新部门人员分布数据
```http
GET /api/v1/lcoa/sys_club/latest
```
**响应示例：**
```json
{
  "code": 200,
  "message": "操作成功",
  "data": [
    {
      "id": 1,
      "department": "采购部",
      "personnel_count": "15",
      "timeout_count": "2"
    }
  ]
}
```

### 4. SysXiangxi（详细信息）接口

#### 4.1 获取详细信息最新日期
```http
GET /api/v1/lcoa/sys_xiangxi/latest_date
```

#### 4.2 获取最新详细信息数据
```http
GET /api/v1/lcoa/sys_xiangxi/latest
```
**响应示例：**
```json
{
  "code": 200,
  "message": "操作成功",
  "data": [
    {
      "时间": "2025-03-21",
      "姓名": "张三",
      "部门": "采购部",
      "流程状态": "待处理",
      "数量": "5"
    }
  ]
}
```

#### 4.3 获取最近七天数据统计
```http
GET /api/v1/lcoa/sys_xiangxi/daily_stats
```
**响应示例：**
```json
{
  "code": 200,
  "message": "操作成功",
  "data": [
    {
      "date": "2025-03-21",
      "count": 150
    },
    {
      "date": "2025-03-20",
      "count": 135
    }
  ]
}
```

## 快速开始

### 1. 数据库迁移

首先需要创建数据库表：

```bash
# 在项目根目录执行
aerich upgrade
```

或手动创建表（如果使用的是 SQLite）：
```python
from tortoise import Tortoise
from app.models.lcoa import Lcoa, SysNodeal, SysClub, SysXiangxi

async def create_tables():
    await Tortoise.init(
        db_url='sqlite://db.sqlite3',
        modules={'models': ['app.models']}
    )
    await Tortoise.generate_schemas()
```

### 2. 导入测试数据

运行测试数据导入脚本：

```bash
# 方式一：直接运行脚本
python scripts/init_lcoa_data.py

# 方式二：在 Python 环境中导入执行
import asyncio
from scripts.init_lcoa_data import init_lcoa_data
asyncio.run(init_lcoa_data())
```

### 3. 启动服务

```bash
# 启动后端服务
python run.py

# 或使用 uvicorn
uvicorn run:app --reload --host 0.0.0.0 --port 8000
```

### 4. 访问 Dashboard

在浏览器中访问：`http://localhost:8080/oa/dashboard`

## 前端使用示例

### 在 Vue 组件中调用 API

```javascript
import lcoaAPI from '@/api/lcoa'

export default {
  setup() {
    // 获取LCOA 数据总量
    const fetchLcoaCount = async () => {
      try {
        const res = await lcoaAPI.getLcoaCount()
        console.log('LCOA 总量:', res.data.total)
      } catch (error) {
        console.error('获取失败:', error)
      }
    }
    
    // 获取未处理流程数据
    const fetchNodealData = async () => {
      try {
        const res = await lcoaAPI.getSysNodealData()
        console.log('未处理流程数据:', res.data)
      } catch (error) {
        console.error('获取失败:', error)
      }
    }
    
    return {
      fetchLcoaCount,
      fetchNodealData
    }
  }
}
```

## 数据库表结构

### Lcoa 表
| 字段 | 类型 | 说明 |
|------|------|------|
| id | Integer | 主键 ID |
| extracted_date | String(20) | 提取日期 |
| process_id | String(100) | 流程 ID |
| process_title | String(200) | 流程标题 |
| department | String(100) | 所属部门 |
| node_operator | String(100) | 节点操作者 |
| first_receive_time | String(50) | 最初接收时间 |
| last_process_time | String(50) | 最后处理时间 |
| total_duration | String(50) | 总计耗时 |
| total_timeout | String(50) | 总计超时 |

### SysNodeal表
结构与 Lcoa 表相同

### SysClub 表
| 字段 | 类型 | 说明 |
|------|------|------|
| id | Integer | 主键 ID |
| extracted_date | String(20) | 提取日期 |
| department | String(100) | 部门名称 |
| personnel_count | String(50) | 人员数量 |
| timeout_count | String(50) | 超时记录总数 |

### SysXiangxi表
| 字段 | 类型 | 说明 |
|------|------|------|
| id | Integer | 主键 ID |
| extracted_date | String(20) | 提取日期 |
| node_operator | String(100) | 节点操作者（姓名） |
| department | String(100) | 所属部门 |
| node_operation_type | String(100) | 流程状态 |
| quantity | String(50) | 数量 |

## 注意事项

1. **认证授权**：所有接口都需要登录认证，请求头需携带 Token
2. **跨域配置**：前端开发环境需配置代理或使用 CORS
3. **数据格式**：日期格式统一为 `YYYY-MM-DD`
4. **时间格式化**：最新日期接口返回格式为 `MM 月 DD 日`
5. **权限控制**：接口使用了 `DependPermission` 依赖注入进行权限验证

## 技术栈

- **后端框架**：FastAPI
- **ORM**：Tortoise ORM
- **数据验证**：Pydantic
- **前端框架**：Vue 3 + Vite
- **HTTP 客户端**：Axios

## 相关文件

- 接口文档：`basedata/lcoa/api_documentation.md`
- 前端页面：`web/src/views/oa/dashboard/index.vue`
- 路由配置：`app/api/v1/__init__.py`

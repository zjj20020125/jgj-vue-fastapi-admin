# LCOA系统API快速启动指南

## 📋 功能概述

已成功在 vue-fastapi-admin 项目中创建完整的 LCOA系统API，包括：

### ✅ 已完成的功能

1. **后端 API（8个接口）**
   - `/api/v1/lcoa/lcoa/count` - LCOA数据总量统计
   - `/api/v1/lcoa/lcoa` - 获取所有LCOA数据
   - `/api/v1/lcoa/sys_nodeal/count` - 未处理流程总量统计
   - `/api/v1/lcoa/sys_nodeal` - 获取所有未处理流程数据
   - `/api/v1/lcoa/sys_club/latest_date` - 部门最新日期
   - `/api/v1/lcoa/sys_club/latest` - 最新部门人员分布
   - `/api/v1/lcoa/sys_xiangxi/latest_date` - 详细信息最新日期
   - `/api/v1/lcoa/sys_xiangxi/latest` - 最新详细信息
   - `/api/v1/lcoa/sys_xiangxi/daily_stats` - 最近7天统计

2. **前端调用模块**
   - `web/src/api/lcoa.js` - 完整的API封装

3. **数据模型**
   - Lcoa - LCOA流程数据表
   - SysNodeal - 未处理流程数据表
   - SysClub - 部门人员分布统计表
   - SysXiangxi - 详细信息统计表

## 🚀 快速启动步骤

### 步骤 1：数据库迁移

```bash
# 在项目根目录执行
aerich upgrade
```

如果还没有配置 aerich，可以直接运行项目，Tortoise ORM会自动创建表。

### 步骤 2：导入测试数据

```bash
# 运行数据导入脚本
python scripts/init_lcoa_data.py
```

这会向数据库中插入测试数据，包括：
- 2条 LCOA 数据
- 3条 SysNodeal 数据
- 6条 SysClub 数据
- 7条 SysXiangxi 数据

### 步骤 3：测试 API

```bash
# 运行测试脚本
python scripts/test_lcoa_api.py
```

你会看到类似以下输出：
```
============================================================
LCOA API接口测试
============================================================

1️⃣  测试数据统计接口...
   ✓ LCOA表数据量：2
   ✓ SysNodeal表数据量：3
   ✓ SysClub表数据量：6
   ✓ SysXiangxi表数据量：7

2️⃣  测试最新日期查询...
   ✓ SysClub最新日期：2025-03-21
   ✓ SysXiangxi最新日期：2025-03-21

... (更多测试结果)

✅ 所有测试完成！
```

### 步骤 4：启动后端服务

```bash
# 方式一：使用 run.py
python run.py

# 方式二：使用 uvicorn
uvicorn run:app --reload --host 0.0.0.0 --port 8000
```

后端服务将在 `http://localhost:8000` 启动

### 步骤 5：启动前端服务

```bash
# 进入 web 目录
cd web

# 安装依赖（如果还没安装）
npm install

# 启动开发服务器
npm run dev
```

前端服务将在 `http://localhost:5173` 启动

### 步骤 6：访问 Dashboard

在浏览器中访问：`http://localhost:5173/oa/dashboard`

## 📁 新增文件清单

### 后端文件
```
app/
├── models/lcoa.py              # 数据模型（新增）
├── schemas/lcoa.py             # Pydantic Schema（新增）
└── api/v1/lcoa.py              # API 路由（新增）

app/models/__init__.py          # 更新（导入新模型）
app/api/v1/__init__.py          # 更新（注册新路由）
```

### 前端文件
```
web/src/api/lcoa.js             # API 调用封装（新增）
```

### 脚本文件
```
scripts/
├── init_lcoa_data.py           # 数据导入脚本（新增）
└── test_lcoa_api.py            # API 测试脚本（新增）
```

### 文档文件
```
lcoa_api_README.md              # 详细API文档（新增）
LCOA_QUICKSTART.md              # 本快速启动指南（新增）
```

## 🔧 常见问题

### Q1: 数据库表不存在？
**A:** 确保已运行 `aerich upgrade` 或直接启动项目让 Tortoise 自动建表。

### Q2: API返回401错误？
**A:** 所有接口都需要登录认证，请先登录系统获取 Token。

### Q3: 前端无法访问后端？
**A:** 检查前端的 `.env.development` 配置，确保 VITE_APP_BASE_API 指向正确的后端地址。

### Q4: 如何清空测试数据？
**A:** 修改 `scripts/init_lcoa_data.py`，取消注释开头的删除语句：
```python
await Lcoa.all().delete()
await SysNodeal.all().delete()
await SysClub.all().delete()
await SysXiangxi.all().delete()
```

## 🎯 API接口调用示例

### 使用 curl 测试

```bash
# 获取 Token（需要先登录）
TOKEN="your_token_here"

# 测试 LCOA 总量接口
curl -X GET "http://localhost:8000/api/v1/lcoa/lcoa/count" \
  -H "Authorization: Bearer $TOKEN"

# 测试未处理流程数据
curl -X GET "http://localhost:8000/api/v1/lcoa/sys_nodeal" \
  -H "Authorization: Bearer $TOKEN"

# 测试部门人员分布
curl -X GET "http://localhost:8000/api/v1/lcoa/sys_club/latest" \
  -H "Authorization: Bearer $TOKEN"
```

### 在 Vue 组件中使用

```javascript
import lcoaAPI from '@/api/lcoa'

export default {
  async setup() {
    // 获取LCOA 总量
    const lcoaTotal = ref(0)
    try {
      const res = await lcoaAPI.getLcoaCount()
      lcoaTotal.value = res.data.total
    } catch (error) {
      console.error('获取失败:', error)
    }
    
    return { lcoaTotal }
  }
}
```

## 📊 数据流向

```
数据库 (MySQL/SQLite)
    ↓
FastAPI 后端 (/api/v1/lcoa/*)
    ↓
前端 API 模块 (lcoa.js)
    ↓
Vue 组件 (Dashboard.vue)
    ↓
用户界面展示
```

## 🎨 Dashboard页面功能

Dashboard 页面展示了以下数据可视化：

1. **统计卡片**
   - LCOA 数据总量
   - LCOA 未处理流程总量

2. **图表区域**
   - 部门人员分布扇形图（使用 Chart.js）
   - 最近七天数据统计柱状图（使用 Chart.js）

3. **滚动列表**
   - 详细信息滚动展示（每 3 秒自动滚动）

4. **数据表格**
   - 未处理流程数据详情（支持搜索、排序、分页）

## ✨ 下一步

现在你可以：
- 查看详细的 API 文档：`lcoa_api_README.md`
- 根据实际需求修改数据导入脚本
- 自定义 Dashboard 页面的展示样式
- 添加更多的数据分析和可视化功能

祝你使用愉快！🎉

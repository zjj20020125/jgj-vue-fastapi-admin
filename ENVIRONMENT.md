# 环境条件说明

本文档描述「结构件数字化管理舱」（vue-fastapi-admin）项目运行所需的全部环境条件，包括操作系统、运行时版本、依赖服务、可选组件以及各端口的用途。

---

## 一、整体架构

```
┌───────────────┐        ┌───────────────┐        ┌──────────────┐
│   浏览器前端   │  ←──→  │  FastAPI 后端  │  ───→  │  MySQL 数据库 │
│  Vue3 + Vite  │        │  (uvicorn)    │        │  utf8mb4     │
└───────────────┘        └───────────────┘        └──────────────┘
        │                        │
        │                        ├──→ 可选：人员监控服务 (port 5001)
        │                        └──→ 可选：外部数据看板 (port 3000)
        │
        └── 开发期通过 Vite 代理转发 /api/v1 → 后端
            生产期通过 Nginx 反代 /api/ → 后端
```

**技术栈概览**

| 层 | 技术 | 版本 |
|----|------|------|
| 前端框架 | Vue 3 + Vue Router + Pinia | ^3.3.4 |
| 前端 UI | Naive UI + UnoCSS | ^2.34.4 |
| 构建工具 | Vite | ^4.4.6 |
| 包管理 | pnpm（推荐）/ npm | — |
| 后端框架 | FastAPI | 0.111.0 |
| ORM | Tortoise ORM（异步） | 0.23.0 |
| 数据校验 | Pydantic | 2.10.5 |
| ASGI 服务器 | uvicorn | 0.34.0 |
| 数据库 | MySQL（默认）/ SQLite / PostgreSQL | 5.7+ / 8.x |
| 容器化 | Docker（可选） | 17.05+ |

---

## 二、操作系统

项目支持以下操作系统：

| 系统 | 支持情况 | 备注 |
|------|----------|------|
| Windows 10/11 | ✅ 完全支持 | 当前开发环境 |
| Ubuntu 20.04+ | ✅ 完全支持 | 推荐生产环境 |
| CentOS 7+ | ✅ 支持 | 需手动安装 Python 3.11 |
| macOS | ✅ 支持 | 开发环境可用 |
| Docker | ✅ 支持 | 通过 Dockerfile 一键部署 |

**注意**：
- Linux/Mac 环境会自动启用 `uvloop`（高性能事件循环），Windows 则使用默认 asyncio 事件循环
- 时区默认设置为 `Asia/Shanghai`（见 [app/settings/config.py](app/settings/config.py)）

---

## 三、运行时版本要求

### 3.1 Python（后端）

| 项目 | 要求 |
|------|------|
| 版本 | **Python 3.11+**（强制，见 [pyproject.toml](pyproject.toml) `requires-python`） |
| 虚拟环境 | 推荐 `uv venv` 或 `python -m venv venv` |
| 包管理 | pip / uv 均可 |

**核心依赖**（见 [requirements.txt](requirements.txt)）：

| 依赖 | 版本 | 用途 |
|------|------|------|
| fastapi | 0.111.0 | Web 框架 |
| uvicorn | 0.34.0 | ASGI 服务器 |
| tortoise-orm | 0.23.0 | 异步 ORM |
| aerich | 0.8.1 | Tortoise ORM 迁移工具 |
| pydantic | 2.10.5 | 数据校验 |
| pydantic-settings | 2.7.1 | 配置管理 |
| PyMySQL | 1.1.2 | MySQL 异步驱动 |
| mysqlclient | 2.2.7 | MySQL 客户端（需要系统 C 库） |
| passlib + argon2-cffi | — | 密码哈希 |
| pyjwt | 2.10.1 | JWT 鉴权 |
| loguru | 0.7.3 | 日志 |
| python-multipart | 0.0.20 | 文件上传 |
| jinja2 | 3.1.5 | 模板渲染 |
| httpx | 0.28.1 | HTTP 客户端 |

**安装命令**：

```bash
# 方法一：使用 uv（推荐，速度更快）
pip install uv
uv venv
# 激活虚拟环境（Windows）
.venv\Scripts\activate
# 安装依赖
uv add pyproject.toml

# 方法二：使用 pip
python -m venv venv
venv\Scripts\activate    # Windows
# source venv/bin/activate  # Linux/Mac
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

> ⚠️ **mysqlclient 安装注意事项**：在 Windows 上需要 Visual C++ Build Tools；在 Linux 上需要 `libmysqlclient-dev`。如安装失败，可考虑仅使用 PyMySQL。

### 3.2 Node.js（前端）

| 项目 | 要求 |
|------|------|
| 版本 | **Node.js 18.8.0+**（推荐 18.12.0 或 LTS 20.x） |
| 包管理 | **pnpm（推荐）** 或 npm |
| 当前开发环境 | Node v24.6.0（可用） |

**核心依赖**（见 [web/package.json](web/package.json)）：

| 依赖 | 版本 | 用途 |
|------|------|------|
| vue | ^3.3.4 | 前端框架 |
| naive-ui | ^2.34.4 | UI 组件库 |
| vue-router | ^4.2.4 | 路由 |
| pinia | ^2.1.6 | 状态管理 |
| axios | ^1.4.0 | HTTP 客户端 |
| echarts | ^6.0.0 | 图表库 |
| xlsx | ^0.18.5 | Excel 文件处理 |
| unocss | ^0.55.0 | 原子化 CSS |
| vite | ^4.4.6 | 构建工具 |
| sass | ^1.65.1 | CSS 预处理器 |
| vue-i18n | 9 | 国际化 |
| @vicons/ionicons5 | ^0.13.0 | 图标库 |
| @iconify/vue | ^4.1.1 | 图标库 |

**安装命令**：

```bash
cd web
npm i -g pnpm      # 全局安装 pnpm（已安装可跳过）
pnpm i              # 或 npm i
```

---

## 四、数据库配置

### 4.1 MySQL（默认，推荐生产环境）

项目默认使用 MySQL，配置位于 [app/settings/config.py](app/settings/config.py)：

| 配置项 | 默认值 | 说明 |
|--------|--------|------|
| host | localhost | 数据库地址 |
| port | 3306 | 数据库端口 |
| user | root | 用户名 |
| password | zjj520111314 | 密码（⚠️ 生产环境请务必修改） |
| database | fastapi_admin | 数据库名 |
| charset | utf8mb4 | 字符集（支持 emoji 和中文） |

**要求**：
- MySQL 5.7+ 或 MariaDB 10.3+
- 字符集必须为 `utf8mb4`（支持 emoji 和完整中文）
- 数据库需提前创建：`CREATE DATABASE fastapi_admin CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;`
- 用户需有 CREATE、ALTER、INSERT、UPDATE、DELETE、SELECT、INDEX 权限（首次启动会自动建表）

### 4.2 SQLite（可选，开发环境）

如需切换为 SQLite，在 [app/settings/config.py](app/settings/config.py) 中：
1. 注释 `mysql` 连接配置
2. 取消注释 `sqlite` 连接配置
3. 将 `default_connection` 改为 `"sqlite"`

### 4.3 PostgreSQL（可选）

项目已预留 PostgreSQL 配置模板，需额外安装 `tortoise-orm[asyncpg]`。

### 4.4 Redis

**本项目当前未使用 Redis**（已确认代码中无 Redis 依赖）。如未来需要引入缓存或会话存储，可另行添加。

---

## 五、端口规划

| 端口 | 服务 | 配置位置 | 说明 |
|------|------|----------|------|
| **8002** | FastAPI 后端（开发） | [run.py](run.py) | `uvicorn.run("app:app", port=8002)` |
| **3100** | Vite 前端开发服务器 | [web/.env](web/.env) `VITE_PORT=3100` | 开发环境访问入口 |
| **80** | Nginx（Docker 部署） | [deploy/web.conf](deploy/web.conf) | Docker 容器对外端口 |
| **9999** | FastAPI 后端（Docker 内部） | [deploy/web.conf](deploy/web.conf) | Nginx 反代目标 |
| **5001** | 人员监控服务（可选） | [web/build/constant.js](web/build/constant.js) | 外部独立服务，非本项目代码 |
| **3000** | 外部数据看板（可选） | 数据库菜单外链 | Grafana 等外部系统 |

**开发环境端口流向**：

```
浏览器 :3100 (Vite dev server)
   │
   ├── /api/v1/* ──代理──→ http://127.0.0.1:8002  (FastAPI)
   ├── /monitoring-api/* ──代理──→ http://127.0.0.1:5001  (人员监控，可选)
   └── 其他路由 ──→ Vite 处理 (SPA)
```

**生产环境端口流向**（Docker）：

```
浏览器 :80 (Nginx)
   │
   ├── /api/* ──反代──→ http://127.0.0.1:9999  (FastAPI)
   └── /* ──→ /opt/vue-fastapi-admin/web/dist  (静态文件)
```

> ⚠️ 注意：开发环境后端端口是 **8002**，Docker 部署后端端口是 **9999**，两者不一致。修改任一处时需同步更新另一处。

---

## 六、可选组件（PDF/数据工具）

PDF 工具和数据导入功能依赖额外的 Python 库，**这些库不在 [requirements.txt](requirements.txt) 中**，需按需安装。各功能与依赖的对应关系如下：

### 6.1 PDF 工具（[app/api/v1/tools/pdf_tools.py](app/api/v1/tools/pdf_tools.py)）

| 功能 | 依赖库 | 安装命令 | 系统依赖 |
|------|--------|----------|----------|
| PDF 加密/解密 | `pypdf` | `pip install pypdf` | 无 |
| PDF 合并/拆分 | `pypdf` | 同上 | 无 |
| PDF 添加水印 | `pypdf` + `reportlab` | `pip install pypdf reportlab` | 无 |
| PDF 压缩 | `pdfplumber` | `pip install pdfplumber` | 无 |
| PDF 转图片 | `PyMuPDF` | `pip install PyMuPDF` | 无 |
| PDF 转 Word | `pdf2docx` | `pip install pdf2docx` | 无 |
| PDF 转 Excel | `pdfplumber` + `openpyxl` | `pip install pdfplumber openpyxl` | 无 |
| PDF 转 PPT | `PyMuPDF` + `python-pptx` | `pip install PyMuPDF python-pptx` | 无 |
| Word 转 PDF | `docx2pdf` | `pip install docx2pdf` | ⚠️ Windows 需 Microsoft Word；Linux 需 LibreOffice |

**一键安装所有 PDF 工具依赖**：

```bash
pip install pypdf pdfplumber PyMuPDF pdf2docx python-pptx openpyxl reportlab
# Windows 可加：
pip install docx2pdf
```

> 未安装某依赖时，对应 API 会返回 501 错误并提示安装方法，不影响其他功能。

### 6.2 数据统计分析（[app/api/v1/tools/data_tools.py](app/api/v1/tools/data_tools.py)）

| 功能 | 依赖库 | 安装命令 |
|------|--------|----------|
| Excel (.xlsx) 读取 | `openpyxl` | `pip install openpyxl` |
| 旧版 Excel (.xls) 读取 | `xlrd` | `pip install xlrd` |
| CSV 编码自动检测 | `chardet` | `pip install chardet` |

**一键安装**：

```bash
pip install openpyxl xlrd chardet
```

### 6.3 项目数据导入（[app/api/v1/projects/advanced.py](app/api/v1/projects/advanced.py)）

| 功能 | 依赖库 | 安装命令 |
|------|--------|----------|
| 导出 Excel 报表 | `openpyxl` | `pip install openpyxl` |

---

## 七、环境变量配置

### 7.1 后端

后端配置通过 [app/settings/config.py](app/settings/config.py) 的 `Settings` 类管理，**当前未使用 .env 文件加载后端配置**（数据库密码等硬编码在代码中）。

关键配置项：

| 配置项 | 默认值 | 说明 |
|--------|--------|------|
| DEBUG | True | 调试模式（生产环境应设为 False） |
| SECRET_KEY | 硬编码 | JWT 签名密钥（⚠️ 生产环境必须修改） |
| JWT_ACCESS_TOKEN_EXPIRE_MINUTES | 10080 (7天) | Token 过期时间 |
| CORS_ORIGINS | ["*"] | 允许的跨域来源（生产环境应限制） |

> ⚠️ **安全提示**：生产部署前务必修改 `SECRET_KEY`（用 `openssl rand -hex 32` 生成）、数据库密码、关闭 DEBUG、限制 CORS。

### 7.2 前端

前端环境变量文件位于 `web/` 目录：

| 文件 | 用途 |
|------|------|
| [.env](web/.env) | 通用配置（所有环境生效） |
| [.env.development](web/.env.development) | 开发环境覆盖 |
| [.env.production](web/.env.production) | 生产环境覆盖 |

关键变量：

| 变量 | 默认值 | 说明 |
|------|--------|------|
| VITE_TITLE | 结构件数字化管理舱 | 页面标题 |
| VITE_PORT | 3100 | 开发服务器端口 |
| VITE_PUBLIC_PATH | / | 资源公共路径 |
| VITE_USE_PROXY | true | 是否启用开发代理 |
| VITE_BASE_API | /api/v1 | API 基础路径 |

### 7.3 开发代理配置

开发代理配置位于 [web/build/constant.js](web/build/constant.js)：

| 匹配路径 | 转发目标 | 说明 |
|----------|----------|------|
| `/api/v1` | http://127.0.0.1:8002 | 后端 API（主） |
| `/monitoring-api` | http://127.0.0.1:5001 | 人员监控服务（可选） |

> 如修改后端端口（run.py 中的 8002），需同步修改此文件。

---

## 八、快速启动指南

### 8.1 开发环境（本地）

**前提**：已安装 Python 3.11+、Node.js 18+、MySQL 5.7+。

```bash
# 1. 创建数据库
mysql -u root -p -e "CREATE DATABASE fastapi_admin CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"

# 2. 启动后端
cd vue-fastapi-admin
python -m venv venv
venv\Scripts\activate              # Windows
pip install -r requirements.txt
python run.py                      # 后端运行在 :8002

# 3. 启动前端（新终端）
cd web
pnpm i
pnpm dev                           # 前端运行在 :3100

# 4. 访问
# 浏览器打开 http://localhost:3100
# 默认账号：admin / 123456
# API 文档：http://localhost:8002/docs
```

### 8.2 Docker 部署

**前提**：已安装 Docker 17.05+。

```bash
# 方法一：拉取镜像
docker pull mizhexiaoxiao/vue-fastapi-admin:latest
docker run -d --restart=always --name=vue-fastapi-admin -p 9999:80 vue-fastapi-admin

# 方法二：自行构建
docker build --no-cache . -t vue-fastapi-admin
docker run -d --restart=always --name=vue-fastapi-admin -p 9999:80 vue-fastapi-admin

# 访问 http://localhost:9999
```

> Docker 镜像内含 Nginx + 前端构建产物 + 后端服务，使用 SQLite 作为默认数据库。如需 MySQL，需修改 [app/settings/config.py](app/settings/config.py) 并确保容器能访问数据库。

### 8.3 数据库迁移

项目使用 aerich 管理数据库迁移：

```bash
# 生成迁移文件
aerich migrate

# 应用迁移
aerich upgrade
```

---

## 九、开发工具（可选）

| 工具 | 用途 | 安装/使用 |
|------|------|-----------|
| black | Python 代码格式化 | `black ./` |
| isort | import 排序 | `isort ./ --profile black` |
| ruff | Python Linter | `ruff check ./app` |
| eslint | 前端代码检查 | `cd web && npm run lint` |
| prettier | 前端代码格式化 | `cd web && npx prettier --write .` |

快速检查命令（见 [Makefile](Makefile)）：

```bash
make check       # 检查格式 + lint
make format      # 格式化代码
make test        # 运行测试
```

---

## 十、常见问题

### Q1: mysqlclient 安装失败

**Windows**：安装 [Visual C++ Build Tools](https://visualstudio.microsoft.com/visual-cpp-build-tools/) 后重试。

**Linux**：`sudo apt-get install libmysqlclient-dev python3-dev` 后重试。

**替代方案**：仅使用 PyMySQL（纯 Python 实现），无需编译。

### Q2: 前端跨域请求被拒绝

检查后端 CORS 配置（[app/settings/config.py](app/settings/config.py) 中 `CORS_ORIGINS`），开发环境默认允许所有来源。

### Q3: PDF 转 Word 报错「需要配置后端环境」

未安装 `pdf2docx`。运行 `pip install pdf2docx` 即可。

### Q4: 浏览器显示页面大小不一致

项目使用 `html { font-size: 4px }` 配合 rem 单位，部分浏览器有最小字体限制。详见 unocss 配置（[web/unocss.config.js](web/unocss.config.js)）。

### Q5: 端口被占用

```bash
# 查找占用进程
netstat -ano | findstr ":3100 "        # Windows
lsof -i :3100                          # Linux/Mac

# 终止进程
taskkill /PID <PID> /F                 # Windows
kill -9 <PID>                          # Linux/Mac
```

---

## 十一、版本与更新

| 项目 | 信息 |
|------|------|
| 项目名称 | 结构件数字化管理舱 |
| 基础框架 | vue-fastapi-admin by mizhexiaoxiao |
| Python 版本 | 3.11+ |
| Node.js 版本 | 18.8.0+ |
| 当前文档更新日期 | 2026-08-02 |

如项目依赖或配置有变更，请同步更新本文档。

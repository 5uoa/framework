# xf 开发模板

基于 XAI Framework 的开发模板，包含后台管理、前台站点、框架核心和完整 demo CRUD 样板，用于快速开发新业务功能。

## 项目结构

```text
admin/         FastAPI 后台 API（默认端口 8000）
  demo/        demo CRUD 样板（模型、控制器、路由、建表 SQL）
site/          FastAPI 前台 API（默认端口 8100）
  main.py      应用入口、生命周期、自动路由注册
  upload/      附件上传示例（路由、控制器、模型、校验规则）
  storage/     本地上传目录，Git 忽略
framework/     核心框架（配置、数据库、Model、Controller、认证、权限、日志）
front-admin/   Vue3 + Element Plus 后台前端（Vite，默认端口 3000）
front-site/    Nuxt4 前台站点（默认端口 3000）
INIT.SQL       PostgreSQL 初始化脚本（框架表、demo 表及附件表）
```

## 环境要求

- Python、PostgreSQL
- Node.js `>=22.22.3`
- pnpm `9.15.9`（`front-site/package.json` 指定）

## 快速开始

### 1. 初始化数据库

先创建数据库，再执行 `INIT.SQL`。数据库名按实际环境设置，以下命令中的占位内容不要提交到仓库：

```powershell
$env:PGPASSWORD = '<从本机密钥管理器注入>'
$databaseName = '<数据库名>'

& "C:\Program Files\PostgreSQL\18\bin\psql.exe" `
  -h 127.0.0.1 -U postgres `
  -c "CREATE DATABASE `"$databaseName`""

& "C:\Program Files\PostgreSQL\18\bin\psql.exe" `
  -h 127.0.0.1 -U postgres -d $databaseName `
  -f INIT.SQL
```

在 `admin/.env` 中配置框架数据库连接参数：

```dotenv
PG_HOST=<数据库地址>
PG_PORT=5432
PG_DBNAME=<数据库名>
PG_USER=<数据库用户>
PG_PASSWORD=<数据库密码>
```

认证、七牛云等凭据同样通过 `admin/.env` 或进程环境变量注入。`.env` 已被 Git 忽略，README、源码和种子数据中不得写入真实或默认密码。

首次启动后，在 `admin/` 目录通过环境变量创建管理员：

```powershell
cd admin
$env:ADMIN_USERNAME = '<管理员用户名>'
$env:ADMIN_PASSWORD = '<至少 12 位的高强度密码>'
$env:ADMIN_NAME = '<管理员姓名>'
python init_admin.py
Remove-Item Env:ADMIN_PASSWORD
```

密码仅以 bcrypt 哈希写入数据库。

### 2. 启动后台 API

```powershell
cd admin
python main.py
```

默认地址为 `http://127.0.0.1:8000`，接口文档为 `http://127.0.0.1:8000/docs`。

### 3. 启动后台前端

```powershell
cd front-admin
npm install
npm run dev
```

默认地址为 `http://127.0.0.1:3000`。如与前台站点端口冲突，请为其中一个项目指定其他端口。

### 4. 启动前台 API

在项目根目录执行：

```powershell
python -m uvicorn main:app --app-dir site --host 0.0.0.0 --port 8100
```

默认地址为 `http://127.0.0.1:8100`，接口文档为 `http://127.0.0.1:8100/docs`。

前台独立配置放在 `site/.env`。该文件不存在时，`site/main.py` 会复用 `admin/.env` 中的共享数据库和公共配置。站点业务使用的 `form_attachments` 表不带表名前缀，因此站点进程会显式使用空 `PG_PREFIX`；后台进程仍按自身配置运行，不受影响。

常用站点配置：

| 配置项 | 默认值 | 说明 |
| --- | --- | --- |
| `SITE_API_HOST` | `0.0.0.0` | 监听地址 |
| `SITE_API_PORT` | `8100` | 监听端口，由 `python site/main.py` 使用 |
| `SITE_API_RELOAD` | `false` | 是否启用热重载 |
| `SITE_CORS_ORIGINS` | 本地前端地址列表 | 逗号分隔的允许来源 |
| `SITE_UPLOAD_DIR` | `site/storage` | 上传目录，相对路径按项目根解析 |
| `SITE_UPLOAD_MAX_COUNT` | `5` | 单次上传总数量上限 |
| `SITE_UPLOAD_MAX_MB` | `10` | 单文件全局大小上限 |

### 5. 启动前台站点

```powershell
cd front-site
pnpm install
pnpm dev
```

开发环境需要配置 `NUXT_PUBLIC_API_BASE`，例如：

```dotenv
NUXT_PUBLIC_API_BASE=http://127.0.0.1:8100
SITE_URL=http://127.0.0.1:3000
```

生产构建或生成静态站点时必须提供 `SITE_URL`，否则 Nuxt 构建会直接失败。

## Site API 架构

`site/main.py` 与后台保持一致的 FastAPI 应用结构：

- 使用 `framework.config` 加载配置。
- 使用框架生命周期初始化、检测和关闭数据库连接池。
- 注册框架统一错误处理器及请求参数校验错误处理器。
- 自动扫描 `site/<module>/<module>_route.py` 并注册导出的 `router`。
- 路由模块目录名必须与路由文件名前缀一致。

新增前台业务模块时，按以下结构组织：

```text
site/<module>/
  <module>_route.py       FastAPI 路由，必须导出 router
  <module>_controller.py  继承 framework.core.controller.Controller
  <module>_model.py       继承 framework.core.model.Model
```

临时文件、全局重复数据库实现和散落在站点根目录的业务代码不应保留；公共能力统一使用 `framework/`。

## 前台附件接口

上传示例保留原有前端调用路径，相关实现位于 `site/upload/`。

### 上传附件

```text
POST /front/upload/files
Content-Type: multipart/form-data
```

- `form_code`：表单编码，支持 `F03`、`F04`、`F05`、`F06`
- `files`：一个或多个文件

接口返回附件 `id`、`uuid`、`original_name`、`file_ext`、`file_size` 和 `mime_type`。文件扩展名、数量及大小限制统一维护在 `site/upload/rules.py`。

### 下载附件

```text
POST /front/upload/download
Content-Type: application/json

{"uuid": "<附件 uuid>"}
```

附件元数据写入 `form_attachments`，物理文件保存在：

```text
site/storage/<form_code>/<YYYYMMDD>/<uuid>.<ext>
```

存储路径和文件名均由服务端生成。接口会校验表单白名单、扩展名、文件数量、文件大小及存储路径边界，避免使用客户端文件名直接落盘或目录穿越。

健康检查支持 `GET /health` 和 `POST /health`。除健康检查、首页和接口文档外，业务接口统一使用 `POST`。

## 开发新模块

### 后台模块

复制 `admin/demo/` 四件套，修改表名与字段：

```text
demo.sql              建表语句
demo_model.py         Model 层（列表、分页、筛选、软删除）
demo_controller.py    Controller 层（success / error 统一响应）
demo_route.py         路由（前缀 /admin/<module>/，自动注册）
```

约定：

- 所有业务接口使用 `POST`，路径使用 kebab-case，如 `get-demo-list`。
- 权限通过 `Depends(require_permission("demo:list"))` 声明，权限码写入 `x_permission`。
- 软删除使用 `is_deleted = 1`；`destroy-*` 为物理删除。

### 后台前端

复制 `front-admin/src/views/demo/Demo.vue` 并修改 API 路径，在 `front-admin/src/router/index.js` 添加路由，`meta.permission` 对应权限码。

- API 统一通过 `@/utils/request` 调用，不直接使用 `fetch`。
- `request.js` 自动处理 camelCase 与 snake_case 转换。
- 按钮权限使用 `v-permission="'demo:create'"`。
- 菜单与权限配置写入 `x_menu`、`x_permission` 后生效。

### 前台站点

Nuxt4 页面放在 `front-site/app/pages/`，接口统一通过 `front-site/app/composables/useApi.ts` 调用。该请求入口仅使用 `POST`，并自动完成 camelCase 与 snake_case 转换；缺少 `NUXT_PUBLIC_API_BASE` 时会直接报错，不会回退到假数据。

## 项目规则

- 编码约定：`.trae/rules/project_rules.md`
- 不提交 `.env`、日志、`site/storage/`、`node_modules/`、`dist/` 或构建产物。
- 修改后必须执行语法检查和实际功能验证。

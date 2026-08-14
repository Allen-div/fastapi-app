# fastapi测试项目


# FastAPI 异步项目

一个基于 FastAPI 的异步 Web 应用，实现了用户认证、文章管理和收藏功能。

## ✨ 功能特性

- **用户模块**
  - 用户注册
  - JWT 登录认证
  - 用户信息管理
  
- **文章模块**
  - 创建/阅读/更新/删除文章
  - 文章列表分页查询
  - 文章搜索（标题/内容）
  - 文章浏览量统计

- **收藏模块**
  - 添加/取消收藏
  - 查看收藏列表
  - 检查收藏状态

- **技术特性**
  - 异步数据库操作 (aiomysql)
  - SQLAlchemy ORM
  - Alembic 数据库迁移
  - JWT 令牌认证
  - 密码加密 (bcrypt)
  - 自动 API 文档 (Swagger/ReDoc)

## 🛠️ 技术栈

- **框架**: FastAPI 0.104+
- **数据库**: MySQL 5.7+
- **ORM**: SQLAlchemy 2.0+ (异步)
- **数据库驱动**: aiomysql
- **迁移工具**: Alembic
- **认证**: JWT (python-jose)
- **密码加密**: Passlib (bcrypt)
- **配置管理**: Pydantic Settings
- **测试**: Pytest + pytest-asyncio

## 📦 安装部署

### 1. 克隆项目

```bash
git clone <repository-url>
cd fastapi_project
```

### 2. 创建虚拟环境

```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或
venv\Scripts\activate  # Windows
```

### 3. 安装依赖

```bash
pip install -r requirements.txt
```

### 4. 配置环境变量

复制 `.env.example` 并修改为 `.env`：

```bash
cp .env.example .env
```

编辑 `.env` 文件，配置数据库和 JWT 设置：

```env
# Database
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_password
DB_NAME=fastapi_db

# JWT
SECRET_KEY=your-secret-key-change-this-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# App
APP_NAME=FastAPI Project
DEBUG=True
API_V1_PREFIX=/api/v1
```

### 5. 创建数据库

连接到 MySQL 并创建数据库：

```sql
CREATE DATABASE fastapi_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### 6. 数据库迁移

使用 Alembic 进行数据库迁移：

```bash
# 初始化 Alembic（如果尚未初始化）
alembic init migrations

# 生成迁移脚本
alembic revision --autogenerate -m "Initial migration"

# 执行迁移
alembic upgrade head
```

> **注意**: 项目已配置自动创建表，也可以直接运行应用，系统会自动创建表结构（不建议在生产环境使用）。

### 7. 启动服务

```bash
# 开发模式
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# 生产模式
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

### 8. 使用 Docker Compose（可选）

```bash
docker-compose up -d
```

## 📚 API 文档

启动服务后访问：

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### API 端点概览

#### 认证模块 (`/api/v1/auth`)
| 方法 | 端点 | 描述 | 认证 |
|------|------|------|------|
| POST | `/auth/register` | 用户注册 | 否 |
| POST | `/auth/login` | 用户登录 | 否 |

#### 用户模块 (`/api/v1/users`)
| 方法 | 端点 | 描述 | 认证 |
|------|------|------|------|
| GET | `/users/me` | 获取当前用户信息 | 是 |
| PUT | `/users/me` | 更新当前用户信息 | 是 |
| GET | `/users/{user_id}` | 获取用户信息 | 否 |

#### 文章模块 (`/api/v1/articles`)
| 方法 | 端点 | 描述 | 认证 |
|------|------|------|------|
| POST | `/articles` | 创建文章 | 是 |
| GET | `/articles` | 获取文章列表 | 否 |
| GET | `/articles/{article_id}` | 获取文章详情 | 否 |
| PUT | `/articles/{article_id}` | 更新文章 | 是 (作者) |
| DELETE | `/articles/{article_id}` | 删除文章 | 是 (作者) |

#### 收藏模块 (`/api/v1/favorites`)
| 方法 | 端点 | 描述 | 认证 |
|------|------|------|------|
| POST | `/favorites` | 添加收藏 | 是 |
| DELETE | `/favorites/{article_id}` | 取消收藏 | 是 |
| GET | `/favorites/me` | 获取我的收藏列表 | 是 |
| GET | `/favorites/check/{article_id}` | 检查收藏状态 | 是 |

## 💻 使用示例

### 1. 用户注册

```bash
curl -X POST "http://localhost:8000/api/v1/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "john_doe",
    "email": "john@example.com",
    "password": "securepassword123",
    "full_name": "John Doe"
  }'
```

### 2. 用户登录

```bash
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=john_doe&password=securepassword123"
```

响应示例：
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "token_type": "bearer"
}
```

### 3. 创建文章

```bash
curl -X POST "http://localhost:8000/api/v1/articles" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "我的第一篇博客",
    "content": "这是博客的详细内容...",
    "summary": "博客摘要"
  }'
```

### 4. 获取文章列表（带分页和搜索）

```bash
curl "http://localhost:8000/api/v1/articles?skip=0&limit=10&search=博客"
```

### 5. 收藏文章

```bash
curl -X POST "http://localhost:8000/api/v1/favorites" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"article_id": 1}'
```


## 📁 项目结构

```
fastapi_project/
├── app/
│   ├── __init__.py
│   ├── main.py                 # 应用入口
│   ├── core/                   # 核心配置
│   │   ├── __init__.py
│   │   ├── config.py           # 应用配置
│   │   ├── database.py         # 数据库连接
│   │   ├── security.py         # 安全相关（JWT、密码）
│   │   └── dependencies.py     # 依赖注入
│   ├── models/                 # 数据模型
│   │   ├── __init__.py
│   │   ├── user.py
│   │   ├── article.py
│   │   └── favorite.py
│   ├── schemas/                # Pydantic 模型
│   │   ├── __init__.py
│   │   ├── user.py
│   │   ├── article.py
│   │   └── favorite.py
│   ├── api/                    # API 路由
│   │   ├── __init__.py
│   │   ├── __init__.py
│   │   ├── router.py       # 路由聚合
│   │   ├── auth.py         # 认证端点
│   │   ├── users.py        # 用户端点
│   │   ├── articles.py     # 文章端点
│   │   └── favorites.py    # 收藏端点
│   └── services/               # 业务逻辑
│       ├── __init__.py
│       ├── user_service.py
│       ├── article_service.py
│       └── favorite_service.py
├── migrations/                 # Alembic 迁移文件
│   └── versions/
├── tests/                      # 测试文件
├── .env                        # 环境变量
├── .env.example               # 环境变量示例
├── alembic.ini                # Alembic 配置
├── requirements.txt           # 项目依赖
└── docker-compose.yml        # Docker 编排
```

## 🔧 常用命令

### 数据库迁移

```bash
# 创建迁移脚本
alembic revision --autogenerate -m "描述修改"

# 应用迁移
alembic upgrade head

# 回滚迁移
alembic downgrade -1

# 查看迁移历史
alembic history
```


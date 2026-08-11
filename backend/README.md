# 流浪动物防重复救助系统 — 后端

基于 Python FastAPI 的后端服务,提供用户端、管理端接口与 AI 重复检测能力。

## 技术栈

- Python 3.12 + FastAPI + Uvicorn
- SQLAlchemy 2.0(ORM)+ Alembic 迁移策略
- MySQL 8 / SQLite(开发用)
- JWT 鉴权,用户/管理员双角色
- 多模态大模型(OpenAI 兼容 API)做图文重复判断

## 快速开始

```bash
# 1. 创建虚拟环境并安装依赖
python -m venv .venv
.venv\Scripts\activate            # Windows
pip install -r requirements.txt
pip install -r requirements-dev.txt   # 测试用

# 2. 配置环境变量
# 复制 .env,填写数据库等配置。开发期可用 sqlite 免安装:
# DATABASE_URL=sqlite:///./dev.db

# 3. 启动服务(自动建表)
uvicorn app.main:app --reload --port 8000
```

访问 `http://127.0.0.1:8000/docs` 查看 Swagger 接口文档。

## 开发模式能力(无需真实凭据即可跑通)

| 能力 | 说明 |
| --- | --- |
| 免微信登录 | `WX_APPID/WX_SECRET` 未配置时,以 `dev_{code}` 派生 openid |
| 开发管理员 | `POST /api/auth/dev-login`(仅 DEBUG=true 可用)直接发指定角色 token |
| 本地文件上传 | OSS 未配置时,文件存 `uploads/` 并由 `/uploads` 静态托管 |
| AI 降级 | 未配置 AI 模型时,自动退化为"文本相似度 + 定位距离"本地判断 |

## 环境变量(.env)

| 变量 | 说明 |
| --- | --- |
| `DATABASE_URL` | 数据库连接串 |
| `REDIS_URL` | Redis(预留) |
| `JWT_SECRET_KEY` | JWT 密钥(生产必改) |
| `WX_APPID / WX_SECRET` | 微信小程序凭据 |
| `ADMIN_OPENIDS` | 管理员 openid 白名单,逗号分隔 |
| `OSS_*` | 对象存储配置(可选) |
| `AI_API_KEY / AI_API_BASE_URL / AI_MODEL` | 多模态模型 API 配置(可选) |
| `DUP_*` | AI 重复检测权重与阈值 |

## 接口概览

| 模块 | 接口 |
| --- | --- |
| 认证 | `POST /api/auth/wxlogin`、`GET /api/auth/me`、`POST /api/auth/dev-login` |
| 留言 | `POST/GET /api/messages`、`GET/DELETE /api/messages/{id}`、`GET /api/messages/my` |
| 评论 | `POST/GET /api/messages/{id}/comments` |
| 上传 | `POST /api/upload` |
| AI | `GET /api/messages/{id}/duplicates` |
| 管理端 | `/api/admin/duplicates`、`/merge`、`/messages`、`/comments`、`/users`、`/duplicates/{id}/ignore` |
| 系统 | `GET /health` |

## 测试

```bash
.venv\Scripts\python -m pytest --cov=app
```

33 个用例,覆盖登录、留言、评论、上传、AI 检测、管理操作全流程,覆盖率约 89%。

## 目录结构

```
app/
├── main.py            # 应用入口(建表、静态托管、CORS)
├── config.py          # 配置(环境变量 + 检测权重)
├── database.py        # 引擎与会话
├── models/            # SQLAlchemy 模型(7 张表)
├── schemas/           # Pydantic 校验模型
├── routers/           # auth/message/comment/duplicate/upload/admin
├── core/              # JWT 与角色鉴权
├── services/          # AI 重复检测、微信登录
└── utils/             # 地理距离计算
tests/                 # pytest 测试
uploads/               # 本地文件存储(运行时生成)
```

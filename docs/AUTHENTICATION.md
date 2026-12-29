# 账号与认证配置

本文说明 HanboweiOJ 内部试用阶段的账号初始化方式。当前不开放公开注册，账号由管理员或教师创建。

## 1. 本地环境变量

复制根目录的 `.env.example` 为 `.env`。至少替换以下两个独立密钥：

- `CSRF_SECRET`：签名浏览器 CSRF 令牌。
- `RATE_LIMIT_SECRET`：对登录用户名和 IP 做 HMAC 摘要，避免 Redis 键直接暴露原始标识。

在 PowerShell 中分别运行两次以下命令，并将两次不同的输出填入 `.env`：

```powershell
py -c "import secrets; print(secrets.token_urlsafe(48))"
```

不要将真实密钥提交到 Git，也不要发送到聊天或工单。示例文件中的 `REPLACE_...` 占位值会被 API 拒绝。

本地 HTTP 开发使用：

- `SESSION_COOKIE_SECURE=false`
- `SESSION_COOKIE_SAMESITE=lax`
- `CORS_ORIGINS=http://localhost:3000`
- `NEXT_PUBLIC_API_BASE_URL=http://localhost:8000`（必须填写浏览器可访问的 API 地址；若本地 API 映射到 8002 端口，就改为 `http://localhost:8002`）

前端 API 地址在 Docker 构建时写入静态资源；修改 `NEXT_PUBLIC_API_BASE_URL` 后需要重新构建 Web 容器。

正式 HTTPS 环境必须设置 `SESSION_COOKIE_SECURE=true`，并将 `CORS_ORIGINS` 精确设置为实际前端 Origin。不要使用通配符。

## 2. 初始化数据库与第一个管理员

在项目根目录启动服务：

```powershell
docker compose up --build -d
docker compose exec api python -m alembic upgrade head
docker compose exec api python -m app.bootstrap_admin
```

管理员初始化命令会交互式要求输入用户名、显示名称和密码。密码通过隐藏输入读取，不应写入命令参数或日志。至少 12 个字符。该命令在数据库中已有管理员时会拒绝再次初始化。

## 3. 账号创建规则

- 管理员可创建教师账号：`POST /api/v1/admin/teachers`
- 管理员或教师可创建学生账号：`POST /api/v1/teacher/students`
- 账号创建必须携带有效登录会话、允许的 Origin 和 CSRF 请求头。
- 初始密码至少 12 个字符，服务端使用 Argon2id 哈希；API 不返回密码或密码哈希。
- 学生不能创建账号；当前没有公开注册接口。

## 4. 浏览器认证接口

| 方法 | 路径 | 用途 |
|---|---|---|
| GET | `/api/v1/auth/csrf` | 获取 CSRF 令牌并设置可读 CSRF Cookie |
| POST | `/api/v1/auth/login` | 验证账号并设置 HttpOnly 会话 Cookie |
| POST | `/api/v1/auth/logout` | 校验 Origin/CSRF，撤销当前会话并清除 Cookie |
| POST | `/api/v1/auth/password` | 修改当前密码并撤销全部现有会话，要求重新登录 |
| GET | `/api/v1/auth/me` | 获取当前登录用户 |

登录、退出、密码修改和账号创建等状态变更请求必须同时发送允许列表中的 `Origin`，以及与 CSRF Cookie 完全匹配的 `X-CSRF-Token` 请求头。前端应先请求 `/csrf`，读取返回值并在状态变更请求中携带该请求头。

客户端 IP 当前仅取自 ASGI 连接信息，不信任任意 `X-Forwarded-For`。若以后部署在反向代理后，应先明确可信代理范围，再配置代理转发支持。

## 5. 当前实现与试用边界

- 平台采用管理员创建教师账号、管理员/教师创建学生账号的内部账号模式，不开放学生自行注册。
- 管理员、教师、学生的会话认证和角色权限由服务端校验；所有状态变更请求仍须遵循 Origin 与 CSRF 校验。
- 账号创建、课程/班级/作业、学习档案、比赛和课时管理功能的可用范围，以当前 `main` 的代码、迁移和 CI 结果为准；本文件不以早期开发阶段的功能缺口描述当前状态。
- 内部试用必须使用独立账号，不共用管理员账号；学生初始密码通过线下安全方式交付，首次登录后修改。
- 本机试用保留 `SESSION_COOKIE_SECURE=false` 仅适用于 localhost HTTP；任何 HTTPS 部署必须设为 `true` 并精确配置允许的前端 Origin。
- 不得将 `.env`、密钥、密码或会话 Cookie 提交到 Git、截图或聊天记录。
- 学生 C++17 代码真实执行仍未开放：没有完成生产级独立 Runner 服务端、隔离沙箱、资源限制、禁网、隐藏测试保护和对抗验收前，不得开放代码执行或题目发布。提交队列状态不等于评测结果。

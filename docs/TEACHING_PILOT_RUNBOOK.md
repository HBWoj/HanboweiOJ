# 明日教学试用操作手册（本机安全试用）

> 适用范围：教师在一台 Windows + Docker Desktop 电脑上启动 HanboweiOJ，进行小规模内部教学演示/试用。本文不是公网部署指南，也不代表在线 C++17 自动评测已可用。

## 0. 明确本次试用边界

**可以优先试用：**
- 登录、管理员/教师创建学生账号；
- NOI 知识体系、课程列表与课程详情；
- 班级管理、学生加入班级、课程学习进度；
- 已存在且已发布的题目/作业、学习档案和教师班级学习分析（以当前数据为准）；
- 比赛页面和已配置的比赛管理流程（正式比赛前先用测试账号演练）。

**本次不要依赖：**
- 学生提交 C++17 后获得真实编译/运行结果。当前仓库没有可执行 Runner 服务端和隔离沙箱，提交只会进入持久化队列，不会执行；
- 新建题目自动开放发布。默认 `ALLOW_PROBLEM_PUBLICATION=false`，发布保持关闭是安全门禁，不要为赶进度将其打开；
- 多台学生设备通过局域网/公网访问。Compose 端口只绑定 `127.0.0.1`，这是本机试用配置；
- 将该版本当作生产服务或公开注册平台。

如果明天需要学生独立设备访问、真实在线判题或正式竞赛，请先完成独立部署与 Runner 安全验收，不要直接暴露当前本机服务。

## 1. 启动前准备

在 Windows PowerShell 中进入项目根目录（包含 `compose.yaml` 的目录）：

```powershell
git status --short
git branch --show-current
git rev-parse --short HEAD
docker version
docker compose version
```

如果本地还没有最新分支，先同步远端：

```powershell
git fetch origin
git switch main
git pull --ff-only origin main
```

如果提示本地不存在该分支，使用：

```powershell
git switch --track -c main origin/main
```

确认使用已合并到默认分支的 `main`。最近代码集成提交为 `7de0aff019da08ba32995053876cc96187e3fda8`（PR #31，比赛计分算法版本化及迁移 `0014_contest_scoring_version`）；项目状态文档 HEAD `07d307facd1bc6141c632a41d230207f2dae65fd` 的 CI run `50223897556` 中 frontend、backend、container-images 三个 Job 全部 success。PR #31 合并后代码 CI run `50223558984` 也全部 success，后端 477 passed、1 warning，Ruff、PostgreSQL 迁移至 0014、前端生产构建、non-root 镜像和 Compose 健康检查通过。后续文档提交可能使 HEAD 前进；同步后仍需核对 `git rev-parse --short HEAD`，不得把未通过 CI 的代码提交用于教学试用。同步后用 `git rev-parse --short HEAD` 核对实际提交。若本地工作区有未提交改动，先备份并确认，不要直接覆盖。

首次配置环境文件：

```powershell
Copy-Item .env.example .env
py -c "import secrets; print(secrets.token_urlsafe(48))"
py -c "import secrets; print(secrets.token_urlsafe(48))"
```

将两次不同输出分别填入 `.env` 的 `CSRF_SECRET` 和 `RATE_LIMIT_SECRET`。同时将 `POSTGRES_PASSWORD` 改为本机独有的强密码。Compose 会根据 `POSTGRES_USER`、`POSTGRES_PASSWORD`、`POSTGRES_DB` 自动构造容器内部数据库连接串；`.env` 中的 `DATABASE_URL` 仅供在 Compose 外直接运行后端时参考，若采用这种方式也要同步更新。保留：
- `CORS_ORIGINS=http://localhost:3000`
- `SESSION_COOKIE_SECURE=false`（仅限本机 HTTP 试用）
- `NEXT_PUBLIC_API_BASE_URL=http://localhost:8000`
- `ALLOW_PROBLEM_PUBLICATION=false`

不要把真实 `.env` 发到聊天、截图、工单或 Git 仓库。

## 2. 启动服务与数据库迁移

```powershell
docker compose up --build -d
docker compose ps
docker compose exec api python -m alembic upgrade head
```

首次启动后创建管理员（命令会在终端中交互式读取密码，不要把密码写入命令行）：

```powershell
docker compose exec -it api python -m app.bootstrap_admin
```

管理员至少 12 位密码。请妥善保管，不要把管理员账号借给学生。管理员首次登录后可在工作台修改密码。

## 3. 启动验收（必须逐项通过）

```powershell
Invoke-RestMethod http://localhost:8000/health
docker compose ps
docker compose logs --tail 100 api
docker compose logs --tail 100 web
```

健康检查应返回：

```json
{"status":"ok","service":"hanbowei-oj-api"}
```

浏览器依次打开：
- 前端：http://localhost:3000
- API 文档：http://localhost:8000/docs

前端能正常打开、API 健康检查成功、数据库迁移成功后，再进入下一步。若失败，先查看对应容器日志；不要删除数据库卷来“修复”问题。

## 4. 建立教师与学生试用账号

1. 使用管理员账号登录前端。
2. 在工作台“创建账号”区域创建教师账号；登录账号只使用字母、数字、下划线或连字符，长度 3–32。
3. 退出管理员账号，用教师账号登录。
4. 由教师在工作台创建学生账号。每个学生使用独立账号，不共用账号。
5. 初始密码至少 12 位，通过线下安全方式单独交给对应学生；提醒首次登录后修改密码。
6. 不要在投影、公开群聊或共享文档中展示密码。

建议先建立 1 个教师账号、2 个测试学生账号，完成整个流程后再创建正式试用账号。

## 5. 课前功能冒烟测试

使用测试账号按以下顺序演练：

- 管理员：登录、创建教师、退出；
- 教师：登录、创建学生、进入班级管理；
- 教师：创建班级并将测试学生加入班级；
- 学生：登录，打开知识体系、课程列表和一节课程详情；
- 学生：标记课程完成，再打开学习档案检查进度；
- 教师：打开对应班级学习分析，确认只能看到自己班级的汇总；
- 如要试用作业：先确认题库中确有已发布题目版本，再创建作业并用学生账号验证可见性和开放时间；
- 如要试用比赛：先用测试账号检查比赛时间、报名/邀请、题目可见时间和排行榜口径，不要直接用真实学生做首次演练。

题库为空或没有已发布题目时，不要把“创建作业”当作可用闭环；可先使用课程学习和课堂讲解进行试用。

## 6. 明天上课建议流程

1. 教师先登录并打开课程/知识体系页面。
2. 投影讲解课程内容；学生用各自账号阅读课程。
3. 课中让学生标记完成课程，并口头/纸笔完成教师准备的练习。
4. 若已有已发布题目，布置少量作业并检查学生端的作业可见性；不要要求学生依赖自动判题反馈。
5. 课后教师查看班级学习进度和学习分析，结合课堂观察给出建议。统计信号只是辅助证据，不应单独作为能力结论。

## 7. 停机、备份与故障处理

查看运行状态：

```powershell
docker compose ps
docker compose logs --tail 200 api
docker compose logs --tail 200 web
```

正常停止（保留数据库和题目文件卷）：

```powershell
docker compose down
```

**不要使用 `docker compose down -v`**，该命令会删除持久化数据卷。正式教学前应另行完成数据库备份与恢复演练；当前本机试用不应存放唯一副本的重要学生数据。

## 8. 试用结束后的验收记录

至少记录：
- 使用的 Git commit；
- Docker Compose 四个核心服务（db、redis、api、web）的健康状态；
- 管理员、教师、学生登录是否成功；
- 班级创建/加入、课程访问、课程进度是否成功；
- 作业/比赛是否有真实可用数据；
- 所有错误及对应日志时间；
- 是否误把提交队列当成了在线评测（必须为否）。

发现权限越界、学生能看到他人档案、隐藏测试数据暴露、登录/CSRF 异常或容器健康检查失败时，立即停止试用并保留日志，不要继续录入真实学生信息。

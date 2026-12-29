# 教学试用操作手册（Windows 本机安全试用）

> 适用范围：教师在一台 Windows + Docker Desktop 电脑上启动 HanboweiOJ，进行小规模内部教学演示/试用。本文不是公网部署指南，也不代表在线 C++17 自动评测已可用。

## 0. 明确本次试用边界

**可以优先试用：**
- 登录、管理员/教师创建学生账号；
- NOI 知识体系、课程列表与课程详情；
- 班级管理、学生加入班级、课程学习进度；
- 已存在且已发布的题目/作业、学习档案和教师班级学习分析（以当前数据为准）；
- 课时账户、课时包、课时流水、排课、签到、课次取消及管理员冲正；首次演练必须使用测试账号和测试数据；
- 比赛创建、报名/退赛、比赛题目编排和排行榜（正式比赛前先用测试账号演练）。

**本次不要依赖：**
- 学生提交 C++17 后获得真实编译/运行结果。当前仓库没有可执行 Runner 服务端和隔离沙箱，提交只会进入持久化队列，不会执行；
- 新建题目自动开放发布。默认 `ALLOW_PROBLEM_PUBLICATION=false`，发布保持关闭是安全门禁，不要为赶进度将其打开；
- 多台学生设备通过局域网/公网访问。Compose 端口只绑定 `127.0.0.1`，这是本机试用配置；
- 将该版本当作生产服务或公开注册平台。

如果需要学生独立设备访问、真实在线判题或正式竞赛，请先完成独立部署与 Runner 安全验收，不要直接暴露当前本机服务。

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

确认使用已合并到默认分支的 `main`。每次部署前以 GitHub 仓库当前 `main` 指向的提交及其对应 Actions 结果为准，不要沿用本手册中的历史提交号或历史测试数量。同步后执行 `git rev-parse HEAD` 记录完整提交 SHA，并在 GitHub Actions 中确认该提交对应的 backend、frontend、container-images 检查均成功；若最新提交尚无结果或有失败，不得把它作为试用版本。若本地工作区有未提交改动，先备份并确认，不要直接覆盖。

### 推荐：一条命令完成首次启动

在项目根目录执行：

```powershell
./scripts/Start-TeachingPilot.ps1
```

脚本会检查 Docker Engine、在首次安装时复制环境模板并生成随机数据库密码及两个独立密钥、验证 Compose 配置、构建启动服务、执行数据库迁移，并等待 API 与前端健康检查。密钥只写入本机 `.env`，不会打印到终端或上传。脚本不会删除数据库卷，也不会自动创建管理员。

**已有教学数据的电脑：** 必须保留原来的 `.env`，尤其是 `POSTGRES_PASSWORD`。如果原 `.env` 丢失，请先从安全备份恢复；不要让脚本为已有数据库生成新密码。脚本检测到 PostgreSQL 数据卷但缺少 `.env` 时会停止。

脚本完成后，首次安装才执行管理员初始化：

```powershell
docker compose exec -it api python -m app.bootstrap_admin
```

### 手动启动（脚本不可用时）

先按以下方式配置环境文件：

```powershell
Copy-Item .env.example .env
py -c "import secrets; print(secrets.token_hex(32))"
py -c "import secrets; print(secrets.token_urlsafe(48))"
py -c "import secrets; print(secrets.token_urlsafe(48))"
```

将三次输出分别填入 `.env` 的 `POSTGRES_PASSWORD`、`CSRF_SECRET` 和 `RATE_LIMIT_SECRET`。保留 `ALLOW_PROBLEM_PUBLICATION=false`、`CORS_ORIGINS=http://localhost:3000`、`SESSION_COOKIE_SECURE=false`（仅限本机 HTTP）及 `NEXT_PUBLIC_API_BASE_URL=http://localhost:8000`。Compose 会根据数据库变量自动构造容器内连接串；`DATABASE_URL` 仅供 Compose 外运行后端时使用。

```powershell
docker compose config --quiet
docker compose up --build -d
docker compose exec api python -m alembic upgrade head
```

不要把真实 `.env` 发到聊天、截图、工单或 Git 仓库。

## 2. 启动服务与数据库迁移

使用推荐脚本时，上述构建、迁移和健康检查已经执行；无需重复运行。手动启动时，确认 `docker compose ps` 中服务健康后继续。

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
- 教师/管理员：查看课时账户、课时包和流水；使用测试数据创建课次、完成签到；管理员单独演练取消课次与冲正。先核对流水和余额，再确认页面状态；不得用真实账务数据做首次测试；
- 学生：登录，打开知识体系、课程列表和一节课程详情；
- 学生：标记课程完成，再打开学习档案检查进度；
- 教师：打开对应班级学习分析，确认只能看到自己班级的汇总；
- 如要试用作业：先确认题库中确有已发布题目版本，再创建作业并用学生账号验证可见性和开放时间；
- 如要试用比赛：先用测试账号检查比赛时间、报名/邀请、开始前退赛、题目可见时间和排行榜口径，不要直接用真实学生做首次演练。
- 如需演练提交：只验证提交记录和“待评测/排队中”状态；不得把队列状态解释为 AC/WA，也不得承诺代码已经编译或运行。

题库为空或没有已发布题目时，不要把“创建作业”当作可用闭环；可先使用课程学习和课堂讲解进行试用。

## 6. 课堂试用建议流程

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


### 7.1 数据库与题目测试包备份（试用前先用空数据演练）

> 备份文件可能包含学生账号、学习记录和私有题目测试数据。只保存在受控的本机加密磁盘/受权限保护目录，不上传 Git、网盘公共链接或聊天。不要把备份当作唯一副本。

在项目根目录执行 PowerShell：

```powershell
New-Item -ItemType Directory -Force .\backups | Out-Null
$stamp = Get-Date -Format "yyyyMMdd-HHmmss"

# 1) 在 PostgreSQL 容器内生成 PostgreSQL custom-format 备份，再复制到主机
docker compose exec -T db sh -lc 'pg_dump -U "$POSTGRES_USER" -d "$POSTGRES_DB" -Fc -f /tmp/hanbowei.dump'
if ($LASTEXITCODE -ne 0) { throw "pg_dump failed" }
docker compose cp "db:/tmp/hanbowei.dump" ".\backups\hanbowei-$stamp.dump"
if ($LASTEXITCODE -ne 0) { throw "copy database backup failed" }
docker compose exec -T db rm -f /tmp/hanbowei.dump

# 2) 备份持久化题目测试包目录（若目录为空也会生成空目录备份）
docker compose cp api:/var/lib/hanbowei/test-packages ".\backups\test-packages-$stamp"
if ($LASTEXITCODE -ne 0) { throw "copy test package volume failed" }

# 3) 记录备份文件校验值，便于传输/保存后核对
Get-FileHash ".\backups\hanbowei-$stamp.dump" -Algorithm SHA256
Get-ChildItem ".\backups\test-packages-$stamp" -Recurse -File | Get-FileHash -Algorithm SHA256
```

如需一致性备份，先暂停教师端写入并停止可能写入题目包的服务；备份结束后再恢复服务。数据库备份与测试包目录应使用同一时间窗口。实际目录若没有测试包文件，记录为空即可，不要为制造数据而上传真实隐藏测试。

**恢复演练只能恢复到隔离的测试环境/测试数据库，不能覆盖教学试用中的原数据库：**

1. 先停止测试环境 API 写入；将备份文件复制到测试 PostgreSQL 容器。
2. 在独立测试数据库中创建空库，再执行 `pg_restore --no-owner --no-privileges -d <测试库名> <备份文件>`；不要对正在使用的库直接执行覆盖恢复。
3. 将测试包目录恢复到测试环境对应卷后，核对数据库中题目/测试包引用与文件实际存在情况。
4. 使用测试管理员登录，抽查班级、学员、课时账户/流水、比赛及题目元数据；确认测试包目录权限正常。
5. 记录恢复环境、备份时间、SHA256、恢复结果和抽查项。恢复演练失败时，不得宣称备份可用。

若目前只有一台教学电脑且没有隔离测试环境，先完成备份文件生成与哈希记录，不要在唯一教学实例上试做恢复。可将加密备份复制到独立受控介质作为第二份副本，但不得把密钥与备份放在同一介质。

## 8. 试用结束后的验收记录

至少记录：
- 使用的完整 Git commit SHA，以及该提交对应的 CI 结果；
- Docker Compose 四个核心服务（db、redis、api、web）的健康状态；
- 管理员、教师、学生登录是否成功；
- 班级创建/加入、课程访问、课程进度是否成功；
- 作业/比赛是否有真实可用数据；
- 所有错误及对应日志时间；
- 是否误把提交队列当成了在线评测（必须为否）。

发现权限越界、学生能看到他人档案、隐藏测试数据暴露、登录/CSRF 异常或容器健康检查失败时，立即停止试用并保留日志，不要继续录入真实学生信息。

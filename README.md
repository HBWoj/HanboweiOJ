# HanboweiOJ

面向中国青少年信息学奥赛学习的教学型 Online Judge。首期服务内部学生与教师，使用 C++（GNU++17），以 2025 年修订版 NOI 大纲作为课程映射依据。

产品目标是把知识课程、题库练习、在线评测、课堂教学、竞赛组织和学习复盘连接成完整的教学闭环。

## 核心模块
- **知识体系与课程**：按 NOI 大纲组织级别、主题、知识点和课程内容。
- **题库与提交**：题目版本、样例、知识点标签、C++17 提交和历史记录。
- **课堂与作业**：教师创建班级、管理学生、布置题目作业。
- **比赛中心**：公开报名、私密邀请、按班级邀请、比赛倒计时、教师参赛名单、题目编排、OI/ACM/ICPC/自定义计分、排行榜和赛后逐题成绩；对退赛与取消资格状态保留明确处理规则。
- **自动评测基础**：持久化提交队列、租约与重试、原子结果回写和逐测试点安全元数据。
- **学习档案**：学生可查看个人已完成评测记录、按 NOI 知识点聚合的表现、近期失败提交和错题到期/逾期复习队列；教师可查看本班课程阶段汇总与当前在班学生的逐课完成明细；系统异常与待评测任务不会误计为学生错误。

## 项目文档
- [项目状态与推进日志（优先查看）](docs/PROJECT_STATUS.md)
- [教学试用操作手册（Windows 本机安全试用）](docs/TEACHING_PILOT_RUNBOOK.md)
- [开发交接记录（新会话优先阅读）](docs/DEVELOPMENT_HANDOFF.md)
- [产品需求](docs/PRODUCT_REQUIREMENTS.md)
- [技术架构](docs/ARCHITECTURE.md)
- [课程模型](docs/CURRICULUM_MODEL.md)
- [题目数据规范](docs/PROBLEM_FORMAT.md)
- [领域模型与数据边界](docs/DOMAIN_MODEL.md)
- [MVP API](docs/API_MVP.md)
- [安全与隐私](docs/SAFETY_AND_PRIVACY.md)
- [判题服务边界](judge/README.md)
- [隔离评测 Runner 安全设计与发布门禁](docs/ISOLATED_JUDGE_RUNNER_DESIGN.md)
- [账号与认证配置](docs/AUTHENTICATION.md)
- [开发路线图](docs/ROADMAP.md)

## 本地开发
1. 安装并启动 Docker Desktop，克隆仓库并切换到已验收的 `main`。
2. Windows PowerShell 在项目根目录运行 `./scripts/Start-TeachingPilot.ps1`。脚本会在首次安装时创建 `.env`、生成本机随机密钥、校验 Compose、构建启动服务、执行数据库迁移并等待 API/前端健康检查；不会打印密钥，也不会覆盖已有有效密钥。
3. 首次安装后按脚本末尾提示运行管理员初始化命令：`docker compose exec -it api python -m app.bootstrap_admin`。已有教学数据的实例不要删除 `.env` 或重置数据库密码。
4. 前端：http://localhost:3000；API 健康检查：http://localhost:8000/health；API 文档：http://localhost:8000/docs。完整安全边界和验收步骤见[教学试用操作手册](docs/TEACHING_PILOT_RUNBOOK.md)。

也可分别启动：前端目录执行 `npm ci`、`npm run dev`；后端目录执行 `pip install -e '.[dev]'`、`uvicorn app.main:app --reload`。

## 当前开发状态

已实现账号与服务端会话、角色权限基础、NOI 知识体系与课程页面、题目草稿/版本、班级与作业、比赛管理与计分、C++17 提交 API、持久化判题队列、租约与结果回写、学习档案基础分析，以及前端对应页面。测试数据侧已实现私有内容寻址 POSIX 文件存储、SHA-256 校验、严格 ZIP/Manifest 校验、不可变题目版本绑定和独立审核记录；Worker 控制面已实现任务编排、租约续期/恢复、HMAC 签名 HTTPS Runner 客户端和可选容器配置。

课程覆盖也需区分目录与正文：2025 NOI 知识点目录已覆盖入门级 73、提高级 20、NOI 级 18 个条目；当前平台自动化测试确认入门级已有 74 节已发布课程。提高级/NOI 级课程正文整合与经核验的洛谷练习题映射仍在补齐，分别跟踪 issue #35 和 #34。

**重要限制：仓库尚未包含可执行的 C++17 Runner 服务、独立沙箱监督器或生产级常驻执行 Worker，也未完成生产 Runner HTTP 路由与凭据运维、独立计分复核和真实执行端到端安全验收。因此学生代码不会被编译或执行，提交只会进入持久化队列，不能得到真实评测结果。仓库已有可复用且经过测试的 HMAC 验签/防重放原语，以及仅供未来网关复用的 ASGI 原始请求提取适配器；但尚未集成到生产 Runner HTTP 服务端，也没有独立隔离执行环境。题目发布默认关闭并受安全门禁保护。当前版本是内部教学 MVP 候选，不可作为已完成的生产 OJ 对外开放。**

## 安全原则
- 绝不在 Web/API 进程或宿主机 shell 中直接运行学生代码。
- 隐藏测试数据、标准答案和内部判题路径不得暴露给学生。
- 正式 Runner 必须部署在独立、可销毁的隔离环境，默认禁网、非 root、限制 CPU/内存/进程/文件/运行时间，并通过独立安全评审和对抗测试。
- Redis 限流不可用时，学生提交接口 fail closed。
- 不提交 `.env`、访问令牌、密码或私钥。

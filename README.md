# HanboweiOJ

面向中国青少年信息学奥赛学习的教学型 Online Judge。首期服务内部学生与教师，使用 C++（GNU++17），以 2025 年修订版 NOI 大纲作为课程映射依据。

产品目标是把知识课程、题库练习、在线评测、课堂教学、竞赛组织和学习复盘连接成完整的教学闭环。

## 核心模块
- **知识体系与课程**：按 NOI 大纲组织级别、主题、知识点和课程内容。
- **题库与提交**：题目版本、样例、知识点标签、C++17 提交和历史记录。
- **课堂与作业**：教师创建班级、管理学生、布置题目作业。
- **比赛中心**：公开报名、私密邀请、按班级邀请、比赛倒计时、教师参赛名单、题目编排、OI/ACM/ICPC/自定义计分、排行榜和赛后逐题成绩；对退赛与取消资格状态保留明确处理规则。
- **自动评测基础**：持久化提交队列、租约与重试、原子结果回写和逐测试点安全元数据。
- **学习档案方向**：课程进度、错题、知识点薄弱分析和教师班级报告。

## 项目文档
- [产品需求](docs/PRODUCT_REQUIREMENTS.md)
- [技术架构](docs/ARCHITECTURE.md)
- [课程模型](docs/CURRICULUM_MODEL.md)
- [题目数据规范](docs/PROBLEM_FORMAT.md)
- [领域模型与数据边界](docs/DOMAIN_MODEL.md)
- [MVP API](docs/API_MVP.md)
- [安全与隐私](docs/SAFETY_AND_PRIVACY.md)
- [判题服务边界](judge/README.md)
- [账号与认证配置](docs/AUTHENTICATION.md)
- [开发路线图](docs/ROADMAP.md)

## 本地开发
1. 安装 Docker Desktop。
2. 复制 `.env.example` 为 `.env`，修改数据库密码，并按[账号与认证配置](docs/AUTHENTICATION.md)生成两个独立随机密钥。
3. 在项目根目录运行 `docker compose up --build -d`，再执行数据库迁移和首次管理员初始化（详见认证配置文档）。
4. 前端：http://localhost:3000；API 健康检查：http://localhost:8000/health；API 文档：http://localhost:8000/docs。

也可分别启动：前端目录执行 `npm ci`、`npm run dev`；后端目录执行 `pip install -e '.[dev]'`、`uvicorn app.main:app --reload`。

## 当前开发状态

已实现账号与服务端会话、角色权限基础、NOI 知识体系与课程页面、题目草稿/版本、班级与作业 API、比赛管理与计分、C++17 提交 API、持久化判题队列、提交结果安全回写接口和提交速率限制。前端已有课程、题库、班级、作业和比赛中心页面。

**重要限制：当前尚未部署可执行的 C++17 Runner/生产 Worker，也未完成私有测试包存储与完整性验证。因此学生代码不会被编译或执行，提交会进入持久化队列但不能得到真实评测结果；题目发布仍受保护。当前版本是开发中的 MVP，不可作为已完成的生产 OJ 对外开放。**

## 安全原则
- 绝不在 Web/API 进程或宿主机 shell 中直接运行学生代码。
- 隐藏测试数据、标准答案和内部判题路径不得暴露给学生。
- 正式 Runner 必须部署在独立、可销毁的隔离环境，默认禁网、非 root、限制 CPU/内存/进程/文件/运行时间，并通过独立安全评审和对抗测试。
- Redis 限流不可用时，学生提交接口 fail closed。
- 不提交 `.env`、访问令牌、密码或私钥。

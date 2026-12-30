# HanboweiOJ 自动化开发工具

本文记录项目采用的自动化工具，以及引入它们的目的。优先使用 GitHub Actions 自动运行的工具，避免要求开发者在每台电脑重复安装。

## 已纳入仓库的自动化能力

### GitHub Dependabot

配置：`.github/dependabot.yml`

每周检查以下依赖更新，并通过 Pull Request 提交变更：

- 前端 npm 依赖（`/frontend`）
- 后端 Python 依赖（`/backend`）
- GitHub Actions 工作流依赖

依赖更新仍须经过现有 CI。不要因为 Dependabot 创建了 PR 就直接合并；尤其要关注主版本升级、数据库驱动、Next.js/React、评测 worker 相关依赖。

### GitHub CodeQL

配置：`.github/workflows/codeql.yml`

对 Python 与 JavaScript/TypeScript 代码执行静态安全分析，在 main 分支更新、针对 main 的 Pull Request、每周定时任务和手动触发时运行。

CodeQL 是补充性安全检查，不替代代码审查、pytest、前端类型检查、依赖漏洞检查或线上安全测试。

## 后续候选工具

以下工具暂不自动安装或替换现有实现：

- **Playwright**：建议作为下一项，先为登录、学生做题/提交、教师管理等关键用户路径建立端到端测试，再接入 CI。
- **Semgrep**：可作为 CodeQL 的补充规则扫描；先评估规则噪声，避免重复告警。
- **OpenCode / OpenHands**：属于 AI 开发代理，需要开发者本机或独立隔离环境、模型服务和权限配置。不能仅靠提交仓库配置就视为已经部署。
- **Isolate**：用于评估不可信 C++ 程序的沙箱隔离。必须先审查当前 judge worker 的运行边界、资源限制和权限，再决定是否引入；不能直接把评测服务暴露到公网。

## 安全原则

1. 不在 CI 日志、仓库文件或测试样例中写入真实密钥。
2. 自动化代理不得默认获得生产环境凭据或部署权限。
3. 所有依赖更新和自动生成的代码变更都必须通过项目 CI。
4. 评测系统必须将用户提交的程序视为不可信输入。

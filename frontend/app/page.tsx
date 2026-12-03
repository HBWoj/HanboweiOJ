
import Link from "next/link";

const modules = [
  {
    title: "知识体系",
    desc: "沿着 NOI 大纲建立循序渐进的学习路径。",
    status: "建设中",
  },
  {
    title: "题库练习",
    desc: "把知识点与例题、分层练习和题目关联起来。",
    status: "规划中",
  },
  {
    title: "在线评测",
    desc: "使用隔离的 C++17 判题环境，安全评测代码。",
    status: "规划中",
  },
  {
    title: "学习档案",
    desc: "记录学习进度、提交结果和复习建议。",
    status: "规划中",
  },
];

export default function Home() {
  return (
    <main className="shell">
      <header className="topbar">
        <Link className="brand" href="/">
          Hanbowei<span>OJ</span>
        </Link>
        <div className="homeActions">
          <span className="version">内部开发预览 · v0.1</span>
          <Link className="loginLink" href="/login">登录平台</Link>
        </div>
      </header>

      <section className="hero">
        <p className="eyebrow">LEARN · PRACTICE · REVIEW</p>
        <h1>
          让每一次练习，
          <br />
          都成为真正的进步。
        </h1>
        <p className="intro">
          面向青少年信息学奥赛学习的教学型 Online Judge。
          以知识体系为主线，连接课程、代码练习、自动评测与学习复盘。
        </p>
        <div className="heroNote">
          <span className="dot" />
          平台基础框架已启动，教学功能正在建设中
        </div>
      </section>

      <section className="section">
        <div className="sectionHeading">
          <div>
            <p className="eyebrow">PLATFORM MODULES</p>
            <h2>学习工作台</h2>
          </div>
          <span className="muted">第一阶段 · 工程骨架</span>
        </div>

        <div className="grid">
          {modules.map((module, index) => (
            <article className="module" key={module.title}>
              <span className="moduleIndex">
                0{index + 1}
              </span>
              <h3>{module.title}</h3>
              <p>{module.desc}</p>
              <span className="status">{module.status}</span>
            </article>
          ))}
        </div>
      </section>

      <footer>
        HanboweiOJ · 为理解而学习，不止于通过评测。
      </footer>
    </main>
  );
}

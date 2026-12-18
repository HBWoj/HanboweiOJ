
import Link from "next/link";

const modules = [
  {
    title: "知识体系",
    desc: "按 2025 版 NOI 大纲浏览知识目录与已有课程，课程内容持续完善。",
    status: "知识目录已开放",
  },
  {
    title: "题库练习",
    desc: "浏览可见题目、查看提交记录；当前提交只保存并排队，不执行代码。",
    status: "基础页面已开放",
  },
  {
    title: "在线评测",
    desc: "提交会进入持久化队列；独立 Runner 与沙箱安全验收完成前，不执行学生代码。",
    status: "安全验收中",
  },
  {
    title: "学习档案",
    desc: "汇总已有的已完成评测、知识点表现、待处理提交与复盘入口。",
    status: "基础功能已开放",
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
          课程、题库、班级与比赛基础功能已就绪；真实代码评测尚未开放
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

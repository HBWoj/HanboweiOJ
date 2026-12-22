"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import type { FormEvent } from "react";

import { apiRequest, getCsrfToken, type CurrentUser } from "../../../lib/api";

type KnowledgePoint = {
  id: string;
  title: string;
  domain: string;
  difficulty: number;
  summary: string;
};
type ProblemSummary = {
  id: string;
  slug: string;
  title: string;
  status: string;
  latest_version: number | null;
  latest_version_status: string | null;
  test_package_status: string | null;
  test_package_review_status: string | null;
  knowledge_point_ids: string[];
};
type CatalogResponse = { items: KnowledgePoint[] };

const versionStatusLabels: Record<string, string> = {
  draft: "草稿", review: "审核中", published: "已发布", archived: "已归档",
};
const packageStatusLabels: Record<string, string> = {
  verified: "测试包已校验", rejected: "测试包校验未通过",
};
const reviewStatusLabels: Record<string, string> = {
  pending: "待独立审核", approved: "独立审核通过", rejected: "独立审核未通过",
};

const stageLabels = {
  beginner: "入门级",
  intermediate: "提高级",
  noi: "NOI级",
} as const;

export default function TeacherProblemsPage() {
  const router = useRouter();
  const [user, setUser] = useState<CurrentUser | null>(null);
  const [problems, setProblems] = useState<ProblemSummary[]>([]);
  const [points, setPoints] = useState<KnowledgePoint[]>([]);
  const [stage, setStage] = useState<keyof typeof stageLabels>("beginner");
  const [selectedPoints, setSelectedPoints] = useState<string[]>([]);
  const [slug, setSlug] = useState("");
  const [title, setTitle] = useState("");
  const [statement, setStatement] = useState("");
  const [inputFormat, setInputFormat] = useState("");
  const [outputFormat, setOutputFormat] = useState("");
  const [constraints, setConstraints] = useState("");
  const [sampleInput, setSampleInput] = useState("");
  const [sampleOutput, setSampleOutput] = useState("");
  const [tags, setTags] = useState("");
  const [difficulty, setDifficulty] = useState("入门");
  const [timeLimit, setTimeLimit] = useState("1000");
  const [memoryLimit, setMemoryLimit] = useState("256");
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");

  async function loadProblems() {
    const rows = await apiRequest<ProblemSummary[]>("/api/v1/problems");
    setProblems(rows);
  }

  useEffect(() => {
    let active = true;
    async function load() {
      try {
        const [current, beginner, intermediate, noi, rows] = await Promise.all([
          apiRequest<CurrentUser>("/api/v1/auth/me"),
          apiRequest<CatalogResponse>("/api/v1/curriculum/knowledge-points?stage=beginner"),
          apiRequest<CatalogResponse>("/api/v1/curriculum/knowledge-points?stage=intermediate"),
          apiRequest<CatalogResponse>("/api/v1/curriculum/knowledge-points?stage=noi"),
          apiRequest<ProblemSummary[]>("/api/v1/problems"),
        ]);
        if (!active) return;
        setUser(current);
        if (current.role === "student") {
          router.replace("/dashboard");
          return;
        }
        setPoints([...beginner.items, ...intermediate.items, ...noi.items]);
        setProblems(rows);
      } catch (caught) {
        if (!active) return;
        if (caught instanceof Error && caught.message.includes("登录状态")) {
          router.replace("/login");
        } else {
          setError(caught instanceof Error ? caught.message : "题目管理暂时无法加载。");
        }
      } finally {
        if (active) setLoading(false);
      }
    }
    void load();
    return () => {
      active = false;
    };
  }, [router]);

  const visiblePoints = points.filter((point) => point.id.startsWith(`${stage}.`));
  const pointsById = new Map(points.map((point) => [point.id, point.title]));

  function togglePoint(pointId: string) {
    setSelectedPoints((current) =>
      current.includes(pointId)
        ? current.filter((item) => item !== pointId)
        : [...current, pointId],
    );
  }

  async function createProblem(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");
    setNotice("");
    setSaving(true);
    try {
      const csrfToken = await getCsrfToken();
      const created = await apiRequest<ProblemSummary>("/api/v1/problems", {
        method: "POST",
        headers: { "X-CSRF-Token": csrfToken },
        body: JSON.stringify({
          slug,
          title,
          statement_md: statement,
          input_format: inputFormat,
          output_format: outputFormat,
          constraints_text: constraints,
          samples: [{ input: sampleInput, output: sampleOutput }],
          time_limit_ms: Number(timeLimit),
          memory_limit_mb: Number(memoryLimit),
          knowledge_point_ids: selectedPoints,
          tags: tags.split(",").map((item) => item.trim()).filter(Boolean),
          difficulty: difficulty || null,
          source_license: "original",
        }),
      });
      setNotice(`题目草稿“${created.title}”已保存，版本 v${created.latest_version}。`);
      setSlug("");
      setTitle("");
      setStatement("");
      setInputFormat("");
      setOutputFormat("");
      setConstraints("");
      setSampleInput("");
      setSampleOutput("");
      setTags("");
      setSelectedPoints([]);
      await loadProblems();
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "保存题目失败，请检查填写内容。");
    } finally {
      setSaving(false);
    }
  }

  return (
    <main className="dashboardShell">
      <header className="dashboardTopbar">
        <Link className="brand" href="/">Hanbowei<span>OJ</span></Link>
        <Link className="quietButton" href="/dashboard">返回工作台</Link>
      </header>

      <section className="welcomePanel">
        <p className="eyebrow">TEACHER WORKSPACE · PROBLEM AUTHORING</p>
        <h1>题目管理</h1>
        <p>创建原创题目草稿，并将题目与 2025 版 NOI 知识点准确关联。</p>
      </section>

      {error ? <p className="formError dashboardMessage" role="alert">{error}</p> : null}
      {notice ? <p className="formNotice dashboardMessage" role="status">{notice}</p> : null}
      {loading ? <p className="loadingText">正在加载题目与知识目录…</p> : null}

      {!loading && user && (user.role === "teacher" || user.role === "admin") ? (
        <>
          <section className="dashboardCard">
            <p className="eyebrow">NEW PROBLEM DRAFT</p>
            <h2>创建题目草稿</h2>
            <p className="cardDescription">
              当前版本仅保存题目草稿。测试数据校验、独立审核和安全发布流程完成前，不会开放发布或真实代码评测。
            </p>
            <form className="compactForm" onSubmit={createProblem}>
              <label htmlFor="problemSlug">题目标识（英文小写，以连字符分隔）</label>
              <input id="problemSlug" value={slug} onChange={(event) => setSlug(event.target.value)} minLength={2} maxLength={100} pattern="[a-z0-9]+(?:-[a-z0-9]+)*" placeholder="例如：sum-two-numbers" required />
              <label htmlFor="problemTitle">题目名称</label>
              <input id="problemTitle" value={title} onChange={(event) => setTitle(event.target.value)} maxLength={200} required />
              <label htmlFor="problemStatement">题目描述（支持纯文本/Markdown 源文）</label>
              <textarea id="problemStatement" value={statement} onChange={(event) => setStatement(event.target.value)} rows={6} maxLength={100000} required />
              <label htmlFor="problemInput">输入格式</label>
              <textarea id="problemInput" value={inputFormat} onChange={(event) => setInputFormat(event.target.value)} rows={3} required />
              <label htmlFor="problemOutput">输出格式</label>
              <textarea id="problemOutput" value={outputFormat} onChange={(event) => setOutputFormat(event.target.value)} rows={3} required />
              <label htmlFor="problemConstraints">数据范围与约束</label>
              <textarea id="problemConstraints" value={constraints} onChange={(event) => setConstraints(event.target.value)} rows={3} required />
              <div className="dateFields">
                <div>
                  <label htmlFor="sampleInput">样例输入</label>
                  <textarea id="sampleInput" value={sampleInput} onChange={(event) => setSampleInput(event.target.value)} rows={3} maxLength={20000} required />
                </div>
                <div>
                  <label htmlFor="sampleOutput">样例输出</label>
                  <textarea id="sampleOutput" value={sampleOutput} onChange={(event) => setSampleOutput(event.target.value)} rows={3} maxLength={20000} required />
                </div>
              </div>
              <div className="dateFields">
                <div>
                  <label htmlFor="timeLimit">时间限制（毫秒）</label>
                  <input id="timeLimit" type="number" min="100" max="60000" value={timeLimit} onChange={(event) => setTimeLimit(event.target.value)} required />
                </div>
                <div>
                  <label htmlFor="memoryLimit">内存限制（MB）</label>
                  <input id="memoryLimit" type="number" min="16" max="1048576" value={memoryLimit} onChange={(event) => setMemoryLimit(event.target.value)} required />
                </div>
              </div>
              <label htmlFor="difficulty">难度标记</label>
              <select id="difficulty" value={difficulty} onChange={(event) => setDifficulty(event.target.value)}>
                <option value="入门">入门</option>
                <option value="基础">基础</option>
                <option value="提高">提高</option>
                <option value="进阶">进阶</option>
                <option value="NOI">NOI</option>
              </select>
              <label htmlFor="problemTags">标签（使用英文逗号分隔）</label>
              <input id="problemTags" value={tags} onChange={(event) => setTags(event.target.value)} placeholder="例如：模拟,数组,输入输出" />

              <label htmlFor="knowledgeStage">选择知识阶段</label>
              <select id="knowledgeStage" value={stage} onChange={(event) => setStage(event.target.value as keyof typeof stageLabels)}>
                {Object.entries(stageLabels).map(([key, label]) => (
                  <option key={key} value={key}>{label}</option>
                ))}
              </select>
              <div className="knowledgePicker">
                <p className="fieldHint">选择本题实际考查的知识点。可多选；系统会校验知识点 ID。</p>
                {visiblePoints.map((point) => (
                  <label className="checkboxLabel" key={point.id}>
                    <input type="checkbox" checked={selectedPoints.includes(point.id)} onChange={() => togglePoint(point.id)} />
                    <span>{point.title} <small>· {point.domain} · 难度 {point.difficulty}</small></span>
                  </label>
                ))}
              </div>
              <button className="secondaryButton" type="submit" disabled={saving}>
                {saving ? "正在保存…" : "保存题目草稿"}
              </button>
            </form>
          </section>

          <section className="classroomList">
            <h2>已有题目</h2>
            {problems.length ? problems.map((problem) => (
              <article className="dashboardCard" key={problem.id}>
                <p className="eyebrow">PROBLEM · {problem.slug}</p>
                <h3>{problem.title}</h3>
                <p className="cardDescription">题目状态：{versionStatusLabels[problem.status] ?? problem.status} · 版本：{problem.latest_version ?? "暂无"}</p>
                <p className="fieldHint">
                  当前版本审核状态：{problem.latest_version_status ? versionStatusLabels[problem.latest_version_status] ?? problem.latest_version_status : "暂无版本"}
                  {" · "}
                  {problem.test_package_status ? packageStatusLabels[problem.test_package_status] ?? problem.test_package_status : "尚未上传有效测试包"}
                  {" · "}
                  {problem.test_package_review_status ? reviewStatusLabels[problem.test_package_review_status] ?? problem.test_package_review_status : "尚未完成独立审核"}
                </p>
                <p className="fieldHint">
                  当前版本知识点：
                  {problem.knowledge_point_ids.length
                    ? problem.knowledge_point_ids.map((id) => pointsById.get(id) ?? id).join("、")
                    : "尚未标注；请编辑草稿并补充准确映射。"}
                </p>
                <Link className="quietButton" href={`/problems/${encodeURIComponent(problem.slug)}`}>查看题目</Link>
              </article>
            )) : <p className="emptyState">还没有题目。可以先创建第一道原创题目草稿。</p>}
          </section>
        </>
      ) : null}
      <footer className="dashboardFooter">先把题目写准确，再经过测试数据验证和独立审核后发布。</footer>
    </main>
  );
}

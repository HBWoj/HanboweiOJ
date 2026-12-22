"use client";

import Link from "next/link";
import { Suspense } from "react";
import { useParams, useRouter, useSearchParams } from "next/navigation";
import { useCallback, useEffect, useState } from "react";
import type { FormEvent } from "react";

import { apiRequest, getCsrfToken, type CurrentUser } from "../../../lib/api";

type Sample = { input: string; output: string };
type Problem = {
  id: string;
  slug: string;
  title: string;
  status: string;
  latest_version: number | null;
  version_id: string;
  statement_md: string;
  input_format: string;
  output_format: string;
  constraints_text: string;
  samples: Sample[];
  time_limit_ms: number;
  memory_limit_mb: number;
  knowledge_point_ids: string[];
  tags: string[];
  difficulty: string | null;
};
type SubmissionReceipt = { id: string; status: string; created_at: string };
type SubmissionItem = {
  id: string;
  problem_version_id: string;
  status: string;
  score: number;
  created_at: string;
};

const starterCode = `#include <iostream>
using namespace std;

int main() {
    // 在这里编写你的程序

    return 0;
}
`;

function verdictLabel(status: string) {
  const labels: Record<string, string> = {
    queued: "等待评测",
    compiling: "正在编译",
    judging: "正在评测",
    accepted: "通过",
    wrong_answer: "答案错误",
    time_limit_exceeded: "超过时间限制",
    memory_limit_exceeded: "超过内存限制",
    runtime_error: "运行错误",
    compile_error: "编译错误",
    system_error: "评测系统错误",
  };
  return labels[status] ?? status;
}

function ProblemDetailContent() {
  const params = useParams<{ slug: string }>();
  const router = useRouter();
  const searchParams = useSearchParams();
  const assignmentId = searchParams.get("assignmentId");
  const slug = decodeURIComponent(params.slug);
  const [problem, setProblem] = useState<Problem | null>(null);
  const [user, setUser] = useState<CurrentUser | null>(null);
  const [submissions, setSubmissions] = useState<SubmissionItem[]>([]);
  const [sourceCode, setSourceCode] = useState(starterCode);
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");

  const loadSubmissions = useCallback(async () => {
    const items = await apiRequest<SubmissionItem[]>("/api/v1/submissions?limit=30");
    setSubmissions(items);
  }, []);

  useEffect(() => {
    let active = true;
    async function load() {
      try {
        const [detail, history, currentUser] = await Promise.all([
          apiRequest<Problem>(`/api/v1/problems/${encodeURIComponent(slug)}`),
          apiRequest<SubmissionItem[]>("/api/v1/submissions?limit=30"),
          apiRequest<CurrentUser>("/api/v1/auth/me"),
        ]);
        if (active) {
          setProblem(detail);
          setSubmissions(history);
          setUser(currentUser);
        }
      } catch (caught) {
        if (!active) return;
        if (caught instanceof Error && caught.message.includes("登录状态")) {
          router.replace("/login");
        } else {
          setError(caught instanceof Error ? caught.message : "题目暂时无法打开。");
        }
      } finally {
        if (active) setLoading(false);
      }
    }
    void load();
    return () => {
      active = false;
    };
  }, [router, slug]);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!problem) return;
    setError("");
    setNotice("");
    setSubmitting(true);
    try {
      const csrfToken = await getCsrfToken();
      const result = await apiRequest<SubmissionReceipt>("/api/v1/submissions", {
        method: "POST",
        headers: { "X-CSRF-Token": csrfToken },
        body: JSON.stringify({
          problem_version_id: problem.version_id,
          source_code: sourceCode,
          language: "cpp17",
          ...(assignmentId ? { assignment_id: assignmentId } : {}),
        }),
      });
      setNotice(`提交已保存，编号：${result.id}。当前状态：等待评测。`);
      await loadSubmissions();
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "提交失败，请重试。");
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <main className="dashboardShell">
      <header className="dashboardTopbar">
        <Link className="brand" href="/">Hanbowei<span>OJ</span></Link>
        <Link className="quietButton" href="/problems">返回题库</Link>
      </header>
      {loading ? <p className="loadingText">正在打开题目…</p> : null}
      {error ? <p className="formError dashboardMessage" role="alert">{error}</p> : null}
      {problem ? (
        <>
          <section className="welcomePanel">
            <p className="eyebrow">C++17 · {problem.slug}</p>
            <h1>{problem.title}</h1>
            <p>版本 v{problem.latest_version} · 时间限制 {problem.time_limit_ms} ms · 内存限制 {problem.memory_limit_mb} MB</p>
            <p className="problemVersionId">版本标识：{problem.version_id}</p>
          </section>

          <div className="problemLayout">
            <article className="problemStatement">
              <section className="lessonPanel">
                <h2>题目描述</h2>
                <p className="problemText">{problem.statement_md}</p>
              </section>
              <section className="lessonPanel">
                <h2>输入格式</h2>
                <p className="problemText">{problem.input_format}</p>
              </section>
              <section className="lessonPanel">
                <h2>输出格式</h2>
                <p className="problemText">{problem.output_format}</p>
              </section>
              <section className="lessonPanel">
                <h2>数据范围</h2>
                <p className="problemText">{problem.constraints_text}</p>
              </section>
              <section className="lessonPanel">
                <h2>样例</h2>
                {problem.samples.map((sample, index) => (
                  <div className="sampleIO" key={index}>
                    <div><strong>样例输入 {index + 1}</strong><pre>{sample.input}</pre></div>
                    <div><strong>样例输出 {index + 1}</strong><pre>{sample.output}</pre></div>
                  </div>
                ))}
              </section>
              {problem.knowledge_point_ids.length ? (
                <section className="lessonPanel">
                  <h2>关联知识点</h2>
                  <p>{problem.knowledge_point_ids.join("、")}</p>
                </section>
              ) : null}
            </article>

            {user?.role === "student" ? (
              <aside className="problemSubmitPanel">
                <section className="dashboardCard">
                  <p className="eyebrow">CODE SUBMISSION</p>
                  <h2>提交 C++17 程序</h2>
                  <form className="compactForm" onSubmit={handleSubmit}>
                    <label htmlFor="sourceCode">源代码</label>
                    <textarea
                      id="sourceCode"
                      className="codeInput"
                      value={sourceCode}
                      onChange={(event) => setSourceCode(event.target.value)}
                      maxLength={65536}
                      spellCheck={false}
                      required
                    />
                    <button className="secondaryButton" type="submit" disabled={submitting}>
                      {submitting ? "正在保存…" : "提交代码"}
                    </button>
                  </form>
                  <p className="smallNotice">
                    提交会先进入等待队列。隔离评测服务尚未启用时，不会执行你的代码。
                  </p>
                  {notice ? <p className="formNotice" role="status">{notice}</p> : null}
                </section>
                <section className="dashboardCard">
                  <p className="eyebrow">RECENT SUBMISSIONS</p>
                  <h2>最近提交</h2>
                  {submissions.length ? (
                    <ul className="submissionList">
                      {submissions
                        .filter((item) => item.problem_version_id === problem.version_id)
                        .slice(0, 8)
                        .map((item) => (
                          <li key={item.id}>
                            <span>{verdictLabel(item.status)}</span>
                            <strong>{item.score} 分</strong>
                            <small>{new Date(item.created_at).toLocaleString("zh-CN")}</small>
                            <Link href={`/submissions/${encodeURIComponent(item.id)}`}>查看详情</Link>
                          </li>
                        ))}
                    </ul>
                  ) : (
                    <p className="cardDescription">还没有提交记录。</p>
                  )}
                </section>
              </aside>
            ) : null}
          </div>
        </>
      ) : null}
      <footer className="dashboardFooter">提交后认真复盘，找出错误背后的知识点。</footer>
    </main>
  );
}


export default function ProblemDetailPage() {
  return (
    <Suspense fallback={<main className="dashboardShell"><p className="loadingText">正在打开题目…</p></main>}>
      <ProblemDetailContent />
    </Suspense>
  );
}

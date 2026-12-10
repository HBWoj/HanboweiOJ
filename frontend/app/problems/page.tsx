"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";

import { apiRequest } from "../../lib/api";

type ProblemSummary = {
  id: string;
  slug: string;
  title: string;
  status: string;
  latest_version: number | null;
};

export default function ProblemsPage() {
  const router = useRouter();
  const [problems, setProblems] = useState<ProblemSummary[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;
    apiRequest<ProblemSummary[]>("/api/v1/problems")
      .then((items) => {
        if (active) setProblems(items);
      })
      .catch((caught: unknown) => {
        if (!active) return;
        if (caught instanceof Error && caught.message.includes("登录状态")) {
          router.replace("/login");
        } else {
          setError(caught instanceof Error ? caught.message : "题库暂时无法加载。");
        }
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, [router]);

  return (
    <main className="dashboardShell">
      <header className="dashboardTopbar">
        <Link className="brand" href="/">Hanbowei<span>OJ</span></Link>
        <Link className="quietButton" href="/dashboard">返回工作台</Link>
      </header>
      <section className="welcomePanel">
        <p className="eyebrow">PROBLEM LIBRARY</p>
        <h1>题库练习</h1>
        <p>从已审核发布的题目开始练习，逐步巩固知识点。</p>
      </section>
      {loading ? <p className="loadingText">正在加载题库…</p> : null}
      {error ? <p className="formError dashboardMessage" role="alert">{error}</p> : null}
      {!loading && !error ? (
        problems.length ? (
          <section className="dashboardGrid">
            {problems.map((problem) => (
              <article className="dashboardCard" key={problem.id}>
                <p className="eyebrow">PROBLEM · {problem.slug}</p>
                <h2>{problem.title}</h2>
                <p className="cardDescription">
                  {problem.latest_version ? `题目版本：v${problem.latest_version}` : "题目内容准备中"}
                </p>
                <Link className="secondaryButton problemOpen" href={`/problems/${encodeURIComponent(problem.slug)}`}>
                  查看题目
                </Link>
              </article>
            ))}
          </section>
        ) : (
          <p className="emptyState">题库正在建设中，题目通过审核后将在这里发布。</p>
        )
      ) : null}
      <footer className="dashboardFooter">认真读题、独立思考、提交后复盘。</footer>
    </main>
  );
}

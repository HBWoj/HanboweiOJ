"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";

import { apiRequest } from "../../lib/api";

type Assignment = {
  id: string;
  classroom_id: string;
  title: string;
  instructions: string;
  problem_version_id: string;
  problem_slug: string;
  problem_title: string;
  status: string;
  available_at: string | null;
  due_at: string | null;
};

function displayTime(value: string | null) {
  return value ? new Date(value).toLocaleString("zh-CN") : "未设置";
}

function assignmentState(assignment: Assignment) {
  if (assignment.status !== "published") return "已关闭";
  const now = Date.now();
  if (assignment.available_at && new Date(assignment.available_at).getTime() > now) {
    return "尚未开放";
  }
  if (assignment.due_at && new Date(assignment.due_at).getTime() < now) {
    return "已截止";
  }
  return "进行中";
}

export default function AssignmentsPage() {
  const router = useRouter();
  const [assignments, setAssignments] = useState<Assignment[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;
    apiRequest<Assignment[]>("/api/v1/assignments")
      .then((items) => {
        if (active) setAssignments(items);
      })
      .catch((caught: unknown) => {
        if (!active) return;
        if (caught instanceof Error && caught.message.includes("登录状态")) {
          router.replace("/login");
        } else {
          setError(caught instanceof Error ? caught.message : "作业列表暂时无法加载。");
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
        <button className="secondaryButton" type="button" onClick={() => window.location.reload()}>刷新作业</button>
        <Link className="quietButton" href="/dashboard">返回工作台</Link>
      </header>
      <section className="welcomePanel">
        <p className="eyebrow">CLASS ASSIGNMENTS</p>
        <h1>我的作业</h1>
        <p>按老师安排的时间完成练习。提交后可以查看评测记录。</p>
      </section>
      {loading ? <p className="loadingText">正在加载作业…</p> : null}
      {error ? <p className="formError dashboardMessage" role="alert">{error}</p> : null}
      {!loading && !error ? (
        assignments.length ? (
          <section className="dashboardGrid">
            {assignments.map((assignment) => (
              <article className="dashboardCard" key={assignment.id}>
                <p className="eyebrow">ASSIGNMENT</p>
                <h2>{assignment.title}</h2>
                <p className="cardDescription">状态：{assignmentState(assignment)}</p>
                <p className="cardDescription">题目：{assignment.problem_title}</p>
                {assignment.instructions ? (
                  <p className="cardDescription">作业说明：{assignment.instructions}</p>
                ) : null}
                <div className="contestMeta">
                  <small>开放：{displayTime(assignment.available_at)}</small>
                  <small>截止：{displayTime(assignment.due_at)}</small>
                </div>
                <Link
                  className="secondaryButton problemOpen"
                  href={`/problems/${encodeURIComponent(assignment.problem_slug)}?assignmentId=${encodeURIComponent(assignment.id)}`}
                >
                  打开作业题目
                </Link>
              </article>
            ))}
          </section>
        ) : (
          <p className="emptyState">目前没有当前可见的作业。老师安排的未来作业会在开放时间到达后显示；刚到开放时间时，请点击“刷新作业”。</p>
        )
      ) : null}
      <footer className="dashboardFooter">按时完成，独立思考，认真总结每次错误。</footer>
    </main>
  );
}

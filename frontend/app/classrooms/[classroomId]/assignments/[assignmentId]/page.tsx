"use client";

import Link from "next/link";
import { useParams, useRouter } from "next/navigation";
import { useEffect, useState } from "react";

import { apiRequest, type CurrentUser } from "../../../../../lib/api";

type Assignment = {
  id: string;
  title: string;
  classroom_id: string;
};

type StudentProgress = {
  student_id: string;
  username: string;
  display_name: string;
  submission_count: number;
  latest_status: string | null;
  latest_score: number | null;
  latest_submitted_at: string | null;
  best_score: number | null;
  accepted: boolean;
  pending: boolean;
  system_error_count: number;
};

const verdictLabels: Record<string, string> = {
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

function formatTime(value: string | null) {
  return value ? new Date(value).toLocaleString("zh-CN") : "尚无提交";
}

export default function AssignmentProgressPage() {
  const params = useParams<{ classroomId: string; assignmentId: string }>();
  const router = useRouter();
  const [assignment, setAssignment] = useState<Assignment | null>(null);
  const [progress, setProgress] = useState<StudentProgress[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;
    async function load() {
      try {
        const current = await apiRequest<CurrentUser>("/api/v1/auth/me");
        if (!active) return;
        if (current.role === "student") {
          router.replace("/assignments");
          return;
        }
        const [assignmentItems, progressItems] = await Promise.all([
          apiRequest<Assignment[]>("/api/v1/assignments"),
          apiRequest<StudentProgress[]>(
            `/api/v1/teacher/classrooms/${encodeURIComponent(params.classroomId)}/assignments/${encodeURIComponent(params.assignmentId)}/progress`,
          ),
        ]);
        if (!active) return;
        setAssignment(assignmentItems.find((item) => item.id === params.assignmentId) ?? null);
        setProgress(progressItems);
      } catch (caught) {
        if (!active) return;
        if (caught instanceof Error && caught.message.includes("登录状态")) {
          router.replace("/login");
        } else {
          setError(caught instanceof Error ? caught.message : "作业进度暂时无法加载。");
        }
      } finally {
        if (active) setLoading(false);
      }
    }
    void load();
    return () => {
      active = false;
    };
  }, [params.assignmentId, params.classroomId, router]);

  const submittedCount = progress.filter((item) => item.submission_count > 0).length;
  const acceptedCount = progress.filter((item) => item.accepted).length;
  const pendingCount = progress.filter((item) => item.pending).length;
  const systemErrorCount = progress.reduce((sum, item) => sum + item.system_error_count, 0);

  return (
    <main className="dashboardShell">
      <header className="dashboardTopbar">
        <Link className="brand" href="/">Hanbowei<span>OJ</span></Link>
        <Link className="quietButton" href="/classrooms">返回班级管理</Link>
      </header>
      <section className="welcomePanel">
        <p className="eyebrow">ASSIGNMENT PROGRESS</p>
        <h1>{assignment?.title ?? "作业完成情况"}</h1>
        <p>查看班级提交与评测概况。学生源代码不会出现在此页面。</p>
      </section>
      {loading ? <p className="loadingText">正在加载作业进度…</p> : null}
      {error ? <p className="formError dashboardMessage" role="alert">{error}</p> : null}
      {!loading && !error ? (
        <>
          <section className="dashboardGrid">
            <article className="dashboardCard">
              <p className="eyebrow">CLASS SIZE</p>
              <h2>{progress.length} 人</h2>
              <p className="cardDescription">当前在班学生</p>
            </article>
            <article className="dashboardCard">
              <p className="eyebrow">SUBMITTED</p>
              <h2>{submittedCount} / {progress.length}</h2>
              <p className="cardDescription">至少提交过一次</p>
            </article>
            <article className="dashboardCard">
              <p className="eyebrow">ACCEPTED</p>
              <h2>{acceptedCount}</h2>
              <p className="cardDescription">至少有一次通过</p>
            </article>
            <article className="dashboardCard">
              <p className="eyebrow">PENDING / SYSTEM</p>
              <h2>{pendingCount} / {systemErrorCount}</h2>
              <p className="cardDescription">待评测学生数 / 系统异常次数</p>
            </article>
          </section>
          <section className="classroomList">
            <h2>学生完成情况</h2>
            {progress.length ? (
              <div className="dashboardGrid">
                {progress.map((student) => (
                  <article className="dashboardCard" key={student.student_id}>
                    <div className="classroomHeading">
                      <div>
                        <h3>{student.display_name}</h3>
                        <p>@{student.username}</p>
                      </div>
                      <span className="status">
                        {student.accepted ? "已通过" : student.submission_count ? "已提交" : "未提交"}
                      </span>
                    </div>
                    <p className="cardDescription">提交次数：{student.submission_count}</p>
                    <p className="cardDescription">
                      最近结果：{student.latest_status ? verdictLabels[student.latest_status] ?? student.latest_status : "未提交"}
                      {student.latest_score !== null ? ` · ${student.latest_score} 分` : ""}
                    </p>
                    <p className="cardDescription">
                      最好成绩：{student.best_score === null ? "暂无有效评测" : `${student.best_score} 分`}
                    </p>
                    <p className="cardDescription">最近提交：{formatTime(student.latest_submitted_at)}</p>
                    {student.pending ? <p className="cardDescription">仍有提交正在评测。</p> : null}
                    {student.system_error_count ? (
                      <p className="cardDescription">评测系统异常：{student.system_error_count} 次（不计入最好成绩）</p>
                    ) : null}
                  </article>
                ))}
              </div>
            ) : (
              <p className="emptyState">当前班级没有在班学生。</p>
            )}
          </section>
          <p className="smallNotice">
            说明：系统异常不视为学生答错，也不计入最好成绩；待评测记录单独显示。
          </p>
        </>
      ) : null}
      <footer className="dashboardFooter">用提交记录了解学习进展，给学生具体、可执行的反馈。</footer>
    </main>
  );
}

"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";

import { apiRequest } from "../../lib/api";

type LessonSummary = {
  id: string;
  knowledge_point_id: string;
  title: string;
  stage: string;
  difficulty: number;
  duration_minutes: number;
  version: number;
};

export default function LessonsPage() {
  const router = useRouter();
  const [lessons, setLessons] = useState<LessonSummary[]>([]);
  const [completedLessonIds, setCompletedLessonIds] = useState<string[]>([]);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let active = true;
    Promise.all([
      apiRequest<{ items: LessonSummary[] }>("/api/v1/lessons?stage=beginner"),
      apiRequest<{ lesson_id: string; completed_at: string }[]>("/api/v1/lessons/me/progress"),
    ])
      .then(([data, progress]) => {
        if (!active) return;
        setLessons(data.items);
        setCompletedLessonIds(progress.map((item) => item.lesson_id));
      })
      .catch((caught: unknown) => {
        if (!active) return;
        if (caught instanceof Error && caught.message.includes("登录状态")) {
          router.replace("/login");
        } else {
          setError(caught instanceof Error ? caught.message : "课程暂时无法加载。");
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
        <p className="eyebrow">LEARNING CENTER</p>
        <h1>课程学习</h1>
        <p>从基础知识开始，一课一课学懂、练会，再进入下一步。</p>
      </section>
      {loading ? <p className="loadingText">正在加载课程…</p> : null}
      {error ? <p className="formError dashboardMessage" role="alert">{error}</p> : null}
      {!loading && !error ? (
        lessons.length ? (
          <section className="lessonList">
            {lessons.map((lesson, index) => (
              <Link className="lessonListCard" href={`/lessons/${encodeURIComponent(lesson.id)}`} key={lesson.id}>
                <span className="lessonNumber">
                  第 {index + 1} 课 · 入门级{completedLessonIds.includes(lesson.id) ? " · 已完成" : ""}
                </span>
                <h2>{lesson.title}</h2>
                <p>难度系数 {lesson.difficulty} · 建议用时 {lesson.duration_minutes} 分钟</p>
                <span className="lessonOpen">
                  {completedLessonIds.includes(lesson.id) ? "复习本课 →" : "开始学习 →"}
                </span>
              </Link>
            ))}
          </section>
        ) : (
          <p className="emptyState">课程内容正在逐步建设，敬请期待。</p>
        )
      ) : null}
      <footer className="dashboardFooter">学懂一个知识点，再稳稳地向前一步。</footer>
    </main>
  );
}

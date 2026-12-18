"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useMemo, useState } from "react";

import { apiRequest } from "../../lib/api";

type Stage = "beginner" | "intermediate" | "noi";

type LessonSummary = {
  id: string;
  knowledge_point_id: string;
  title: string;
  stage: Stage;
  difficulty: number;
  duration_minutes: number;
  version: number;
};

const stages: { id: Stage; label: string; description: string }[] = [
  { id: "beginner", label: "入门级", description: "建立 C++ 程序设计基础，逐步掌握基础算法与数据结构。" },
  { id: "intermediate", label: "提高级", description: "在基础知识之上，系统学习更深入的算法与数据结构。" },
  { id: "noi", label: "NOI 级", description: "面向更高阶竞赛要求，强化复杂问题建模与算法分析。" },
];

export default function LessonsPage() {
  const router = useRouter();
  const [lessons, setLessons] = useState<LessonSummary[]>([]);
  const [completedLessonIds, setCompletedLessonIds] = useState<string[]>([]);
  const [stage, setStage] = useState<Stage>("beginner");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let active = true;
    Promise.all([
      apiRequest<{ items: LessonSummary[] }>("/api/v1/lessons"),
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

  const visibleLessons = useMemo(
    () => lessons.filter((lesson) => lesson.stage === stage),
    [lessons, stage],
  );
  const selectedStage = stages.find((item) => item.id === stage)!;
  const stageCounts = useMemo(
    () => Object.fromEntries(stages.map((item) => [
      item.id,
      lessons.filter((lesson) => lesson.stage === item.id).length,
    ])) as Record<Stage, number>,
    [lessons],
  );

  return (
    <main className="dashboardShell">
      <header className="dashboardTopbar">
        <Link className="brand" href="/">Hanbowei<span>OJ</span></Link>
        <Link className="quietButton" href="/dashboard">返回工作台</Link>
      </header>
      <section className="welcomePanel">
        <p className="eyebrow">LEARNING CENTER</p>
        <h1>课程学习</h1>
        <p>依据 NOI 知识体系分级学习。先打牢基础，再逐步进入更高阶内容。</p>
        <div className="compactForm" style={{ maxWidth: "420px", marginTop: "20px" }}>
          <label htmlFor="lessonStage">选择学习级别</label>
          <select
            id="lessonStage"
            value={stage}
            onChange={(event) => setStage(event.target.value as Stage)}
          >
            {stages.map((item) => (
              <option key={item.id} value={item.id}>
                {item.label}（{stageCounts[item.id]} 课）
              </option>
            ))}
          </select>
          <p className="cardDescription">{selectedStage.description}</p>
        </div>
      </section>
      {loading ? <p className="loadingText">正在加载课程…</p> : null}
      {error ? <p className="formError dashboardMessage" role="alert">{error}</p> : null}
      {!loading && !error ? (
        visibleLessons.length ? (
          <section className="lessonList">
            {visibleLessons.map((lesson, index) => (
              <Link className="lessonListCard" href={`/lessons/${encodeURIComponent(lesson.id)}`} key={lesson.id}>
                <span className="lessonNumber">
                  第 {index + 1} 课 · {selectedStage.label}{completedLessonIds.includes(lesson.id) ? " · 已完成" : ""}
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
          <p className="emptyState">
            {selectedStage.label}课程内容正在审核与建设中，当前尚无已发布课程。你仍可在知识体系页面查看该级别的知识目录。
          </p>
        )
      ) : null}
      <footer className="dashboardFooter">学懂一个知识点，再稳稳地向前一步。</footer>
    </main>
  );
}

"use client";

import Link from "next/link";
import { useParams, useRouter } from "next/navigation";
import { useEffect, useState } from "react";

import { apiRequest, getCsrfToken } from "../../../lib/api";

type LessonSection = {
  heading: string;
  paragraphs: string[];
  code?: string;
  code_note?: string;
  input?: string;
  output?: string;
  sample_files?: Record<string, string>;
  expected_files?: Record<string, string>;
};

type LessonProblem = {
  id: string;
  slug: string;
  title: string;
  difficulty: string | null;
  tags: string[];
};

type LuoguProblem = {
  problem_id: string;
  title: string;
  url: string;
  practice_level: string;
  difficulty: string;
  difficulty_basis: string;
  recommendation_reason: string;
  learning_goals: string[];
  verification_status: "verified";
};

type Lesson = {
  id: string;
  title: string;
  stage: "beginner" | "intermediate" | "noi";
  previous_lesson_id: string | null;
  next_lesson_id: string | null;
  duration_minutes: number;
  source: { syllabus: string; printed_pages: number[]; knowledge: string };
  prerequisites: string[];
  objectives: string[];
  core_idea: string;
  classroom_exercises: string[];
  next_lesson: string;
  sections: LessonSection[];
  common_mistakes: { mistake: string; why: string; fix: string }[];
  exercises: { id: string; level: string; prompt: string; input: string; output: string; hint: string }[];
  summary: string[];
  mastery_check: string[];
  luogu_problems: LuoguProblem[];
  teacher_note: string;
};

export default function LessonDetailPage() {
  const params = useParams<{ lessonId: string }>();
  const lessonId = decodeURIComponent(params.lessonId);
  return <LessonDetailContent key={lessonId} lessonId={lessonId} />;
}

function LessonDetailContent({ lessonId }: { lessonId: string }) {
  const router = useRouter();
  const [lesson, setLesson] = useState<Lesson | null>(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);
  const [completedAt, setCompletedAt] = useState<string | null>(null);
  const [matchedProblems, setMatchedProblems] = useState<LessonProblem[]>([]);
  const [practiceBusy, setPracticeBusy] = useState(true);
  const [progressBusy, setProgressBusy] = useState(false);
  const [progressError, setProgressError] = useState("");
  const [practiceError, setPracticeError] = useState("");
  const stageLabel =
    lesson?.stage === "beginner"
      ? "入门级"
      : lesson?.stage === "intermediate"
        ? "提高级"
        : lesson?.stage === "noi"
          ? "NOI级"
          : "C++课程";

  useEffect(() => {
    let active = true;
    apiRequest<Lesson>(`/api/v1/lessons/${encodeURIComponent(lessonId)}`)
      .then((data) => {
        if (active) setLesson(data);
      })
      .catch((caught: unknown) => {
        if (!active) return;
        if (caught instanceof Error && caught.message.includes("登录状态")) {
          router.replace("/login");
        } else {
          setError(caught instanceof Error ? caught.message : "课程暂时无法打开。");
        }
      })
      .finally(() => {
        if (active) setLoading(false);
      });

    apiRequest<{ lesson_id: string; completed_at: string }[]>("/api/v1/lessons/me/progress")
      .then((progress) => {
        if (active) {
          setCompletedAt(progress.find((item) => item.lesson_id === lessonId)?.completed_at ?? null);
          setProgressError("");
        }
      })
      .catch((caught: unknown) => {
        if (!active) return;
        if (caught instanceof Error && caught.message.includes("登录状态")) {
          router.replace("/login");
        } else {
          setProgressError("学习记录暂时无法读取；课程内容仍可正常学习。");
        }
      });

    apiRequest<LessonProblem[]>("/api/v1/lessons/" + encodeURIComponent(lessonId) + "/problems")
      .then((problems) => {
        if (active) {
          setMatchedProblems(problems);
          setPracticeError("");
        }
      })
      .catch((caught: unknown) => {
        if (!active) return;
        if (caught instanceof Error && caught.message.includes("登录状态")) {
          router.replace("/login");
        } else {
          setPracticeError("配套题库暂时无法加载，请稍后重试；这不会影响本课内容。");
        }
      })
      .finally(() => {
        if (active) setPracticeBusy(false);
      });
    return () => {
      active = false;
    };
  }, [lessonId, router]);

  async function toggleLessonCompletion() {
    if (!lesson || progressBusy) return;
    setProgressBusy(true);
    setError("");
    try {
      const csrfToken = await getCsrfToken();
      if (completedAt) {
        await apiRequest<void>(`/api/v1/lessons/${encodeURIComponent(lessonId)}/progress`, {
          method: "DELETE",
          headers: { "X-CSRF-Token": csrfToken },
        });
        setCompletedAt(null);
      } else {
        const result = await apiRequest<{ lesson_id: string; completed_at: string }>(
          `/api/v1/lessons/${encodeURIComponent(lessonId)}/progress`,
          {
            method: "PUT",
            headers: { "X-CSRF-Token": csrfToken },
          },
        );
        setCompletedAt(result.completed_at);
      }
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "保存课程进度失败。");
    } finally {
      setProgressBusy(false);
    }
  }

  return (
    <main className="dashboardShell">
      <header className="dashboardTopbar">
        <Link className="brand" href="/">Hanbowei<span>OJ</span></Link>
        <Link className="quietButton" href="/lessons">返回课程列表</Link>
      </header>
      {loading ? <p className="loadingText">正在打开课程…</p> : null}
      {error ? <p className="formError dashboardMessage" role="alert">{error}</p> : null}
      {lesson ? (
        <article className="lessonArticle">
          <p className="eyebrow">{stageLabel} · C++17</p>
          <h1>{lesson.title}</h1>
          <p className="lessonLead">建议学习时间：{lesson.duration_minutes} 分钟。读懂示例、亲自敲一遍代码，再完成课后练习。</p>
          <section className="lessonPanel">
            <h2>本课学习记录</h2>
            <p>{completedAt ? "已记录本课完成。可以随时重新打开课程复习。" : "学完课程并完成自检后，可以在这里标记完成。"}</p>
            {progressError ? <p className="formError" role="alert">{progressError}</p> : null}
            <button
              className="secondaryButton"
              type="button"
              disabled={progressBusy}
              onClick={() => void toggleLessonCompletion()}
            >
              {progressBusy ? "正在保存…" : completedAt ? "撤销完成标记" : "标记本课已完成"}
            </button>
          </section>
          <section className="lessonPanel">
            <h2>学习前先确认</h2>
            <ul>{lesson.prerequisites.map((item) => <li key={item}>{item}</li>)}</ul>
          </section>
          <section className="lessonPanel">
            <h2>本课学习目标</h2>
            <ul>{lesson.objectives.map((item) => <li key={item}>{item}</li>)}</ul>
          </section>
          <section className="lessonPanel">
            <h2>核心思想</h2>
            <p>{lesson.core_idea}</p>
          </section>
          <section className="lessonPanel">
            <h2>课堂练习</h2>
            <ol>{lesson.classroom_exercises.map((item) => <li key={item}>{item}</li>)}</ol>
          </section>
          {lesson.sections.map((section) => (
            <section className="lessonSection" key={section.heading}>
              <h2>{section.heading}</h2>
              {section.paragraphs.map((paragraph) => <p key={paragraph}>{paragraph}</p>)}
              {section.input !== undefined ||
              section.output !== undefined ||
              section.sample_files ||
              section.expected_files ? (
                <div className="sampleIO">
                  {section.input ? (
                    <div><strong>输入样例</strong><pre>{section.input}</pre></div>
                  ) : null}
                  {section.output !== undefined ? (
                    <div><strong>输出说明</strong><pre>{section.output}</pre></div>
                  ) : null}
                  {Object.entries(section.sample_files ?? {}).map(([filename, contents]) => (
                    <div key={filename}>
                      <strong>示例文件：{filename}</strong><pre>{contents}</pre>
                    </div>
                  ))}
                  {Object.entries(section.expected_files ?? {}).map(([filename, contents]) => (
                    <div key={filename}>
                      <strong>文件结果：{filename}</strong><pre>{contents}</pre>
                    </div>
                  ))}
                </div>
              ) : null}
              {section.code ? <pre className="lessonCode"><code>{section.code}</code></pre> : null}
              {section.code_note ? <p className="lessonNote">{section.code_note}</p> : null}
            </section>
          ))}
          <section className="lessonPanel">
            <h2>常见错误与改正方法</h2>
            {lesson.common_mistakes.map((item) => (
              <div className="mistakeItem" key={item.mistake}>
                <h3>{item.mistake}</h3><p>{item.why}</p><p><strong>改正：</strong>{item.fix}</p>
              </div>
            ))}
          </section>
          <section className="lessonPanel">
            <h2>配套题库练习</h2>
            <p>以下题目仅来自教师审核并正式发布、且明确关联本课知识点的题库。没有匹配题目时，不会用未经核验的外部题号代替。</p>
            {practiceBusy ? (
              <p className="lessonNote">正在加载本课配套题目…</p>
            ) : practiceError ? (
              <p className="formError" role="alert">{practiceError}</p>
            ) : matchedProblems.length ? (
              <ul>
                {matchedProblems.map((problem) => (
                  <li key={problem.id}>
                    <Link href={"/problems/" + encodeURIComponent(problem.slug)}>{problem.title}</Link>
                    {problem.difficulty ? " · 难度：" + problem.difficulty : ""}
                    {problem.tags.length ? " · " + problem.tags.join("、") : ""}
                  </li>
                ))}
              </ul>
            ) : (
              <p className="lessonNote">当前尚无已发布且完成知识点映射的配套题目。教师发布并标注本课知识点后，题目会自动出现在这里。</p>
            )}
          </section>
          <section className="lessonPanel">
            <h2>课后练习</h2>
            {lesson.exercises.map((exercise, index) => (
              <div className="exerciseItem" key={exercise.id}>
                <p className="eyebrow">练习 {index + 1} · {exercise.level}</p>
                <h3>{exercise.prompt}</h3>
                {exercise.input ? (
                  <div className="sampleIO">
                    <div><strong>输入</strong><pre>{exercise.input}</pre></div>
                  </div>
                ) : null}
                <details className="answerDisclosure">
                  <summary>完成后查看参考输出</summary>
                  <pre>{exercise.output}</pre>
                </details>
                <details><summary>查看提示</summary><p>{exercise.hint}</p></details>
              </div>
            ))}
          </section>
          {lesson.luogu_problems?.length ? (
            <section className="lessonPanel">
              <h2>洛谷配套练习</h2>
              <p>以下题目已核对题号、标题、题意与本课知识点匹配关系。请先独立完成，再查看自己的思路是否符合学习目标。</p>
              {lesson.luogu_problems.map((problem) => (
                <article className="exerciseItem" key={problem.problem_id}>
                  <p className="eyebrow">{problem.practice_level} · {problem.difficulty}</p>
                  <h3>{problem.problem_id} · {problem.title}</h3>
                  <p>{problem.recommendation_reason}</p>
                  <ul>{problem.learning_goals.map((goal) => <li key={goal}>{goal}</li>)}</ul>
                  <p className="lessonNote">{problem.difficulty_basis}</p>
                  <a href={problem.url} target="_blank" rel="noreferrer">
                    在洛谷打开题目（{problem.problem_id}）
                  </a>
                </article>
              ))}
            </section>
          ) : null}
          <section className="lessonPanel">
            <h2>本课小结</h2>
            <ul>{lesson.summary.map((item) => <li key={item}>{item}</li>)}</ul>
          </section>
          <section className="lessonPanel">
            <h2>学习自检</h2>
            <ul>{lesson.mastery_check.map((item) => <li key={item}>{item}</li>)}</ul>
          </section>
          <section className="lessonPanel">
            <h2>下一步学习</h2>
            <p>{lesson.next_lesson}</p>
            <nav className="lessonNavigation" aria-label="课程导航">
              {lesson.previous_lesson_id ? (
                <Link className="quietButton" href={`/lessons/${encodeURIComponent(lesson.previous_lesson_id)}`}>
                  ← 上一课
                </Link>
              ) : <span className="lessonNavigationHint">这是本阶段第一课</span>}
              {lesson.next_lesson_id ? (
                <Link className="primaryButton" href={`/lessons/${encodeURIComponent(lesson.next_lesson_id)}`}>
                  学习下一课 →
                </Link>
              ) : <span className="lessonNavigationHint">已完成当前阶段全部课程</span>}
            </nav>
          </section>
          <section className="lessonPanel">
            <h2>大纲知识点对应</h2>
            <p>{lesson.source.knowledge}</p>
          </section>
          <p className="lessonSource">大纲依据：{lesson.source.syllabus}{lesson.source.printed_pages.length ? ` · 印刷页码 ${lesson.source.printed_pages.join("、")}` : ""}</p>
        </article>
      ) : null}
      <footer className="dashboardFooter">理解原理，认真练习，稳步进步。</footer>
    </main>
  );
}

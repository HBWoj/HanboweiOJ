"use client";

import Link from "next/link";
import { useParams, useRouter } from "next/navigation";
import { useEffect, useState } from "react";

import { apiRequest, type CurrentUser } from "../../../../lib/api";

type Classroom = {
  id: string;
  name: string;
  teacher_id: string;
  status: string;
  student_count: number;
};

type KnowledgePointProgress = {
  id: string;
  title: string;
  attempts: number;
  accepted_attempts: number;
  failed_attempts: number;
  failure_rate: number;
  review_signal: "insufficient_data" | "needs_review" | "steady";
  error_types: Record<string, number>;
  evidence_submission_ids: string[];
};

type RecentFailure = {
  submission_id: string;
  problem_slug: string;
  problem_title: string;
  status: string;
  score: number;
  created_at: string;
  knowledge_points: string[];
};

type DailyLearningTrend = {
  day: string;
  total_submissions: number;
  completed_submissions: number;
  accepted_submissions: number;
  failed_submissions: number;
  pending_submissions: number;
  system_errors: number;
  active_students: number;
};

type ClassroomCurriculumLesson = {
  lesson_id: string;
  title: string;
  completed_student_count: number;
  completion_rate: number;
};

type ClassroomCurriculumStage = {
  stage: string;
  stage_label: string;
  total_lesson_count: number;
  completed_lesson_marks: number;
  completion_rate: number;
  students_completed_all_lessons: number;
  lessons: ClassroomCurriculumLesson[];
};

type StudentCurriculumDetail = {
  student_id: string;
  total_lesson_count: number;
  completed_lesson_count: number;
  completion_rate: number;
  lessons: {
    lesson_id: string;
    title: string;
    stage: string;
    completed: boolean;
    completed_at: string | null;
  }[];
};

type ClassroomCurriculumProgress = {
  classroom_id: string;
  active_student_count: number;
  total_lesson_count: number;
  completed_lesson_marks: number;
  completion_rate: number;
  stages: ClassroomCurriculumStage[];
};

type StudentLearningSummary = {
  student_id: string;
  username: string;
  display_name: string;
  total_submission_count: number;
  total_lesson_count: number;
  completed_lesson_count: number;
  lesson_completion_rate: number;
  analyzed_submission_count: number;
  pending_submission_count: number;
  system_error_count: number;
  analysis_limit_reached: boolean;
  knowledge_points: KnowledgePointProgress[];
  recent_failures: RecentFailure[];
};

const verdictLabels: Record<string, string> = {
  wrong_answer: "答案错误",
  time_limit_exceeded: "运行超时",
  memory_limit_exceeded: "内存超限",
  runtime_error: "运行错误",
  compile_error: "编译错误",
};

const reviewSignalLabels: Record<KnowledgePointProgress["review_signal"], string> = {
  insufficient_data: "数据不足，暂不判断",
  needs_review: "建议复习",
  steady: "近期表现稳定",
};

export default function ClassroomLearningPage() {
  const params = useParams<{ classroomId: string }>();
  const classroomId = params.classroomId;
  const router = useRouter();
  const [user, setUser] = useState<CurrentUser | null>(null);
  const [classroom, setClassroom] = useState<Classroom | null>(null);
  const [students, setStudents] = useState<StudentLearningSummary[]>([]);
  const [trend, setTrend] = useState<DailyLearningTrend[]>([]);
  const [curriculum, setCurriculum] = useState<ClassroomCurriculumProgress | null>(null);
  const [studentCurriculumDetails, setStudentCurriculumDetails] = useState<
    Record<string, StudentCurriculumDetail>
  >({});
  const [expandedCurriculumStudentId, setExpandedCurriculumStudentId] = useState<string | null>(null);
  const [curriculumDetailLoadingId, setCurriculumDetailLoadingId] = useState<string | null>(null);
  const [curriculumDetailError, setCurriculumDetailError] = useState("");
  const [trendDays, setTrendDays] = useState<7 | 30 | 90>(30);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [studentQuery, setStudentQuery] = useState("");
  const [signalFilter, setSignalFilter] = useState<
    "all" | "needs_review" | "insufficient_data" | "steady"
  >("all");
  const normalizedStudentQuery = studentQuery.trim().toLocaleLowerCase("zh-CN");
  const visibleStudents = students.filter((student) => {
    const matchesQuery =
      !normalizedStudentQuery ||
      student.display_name.toLocaleLowerCase("zh-CN").includes(normalizedStudentQuery) ||
      student.username.toLocaleLowerCase("zh-CN").includes(normalizedStudentQuery);
    const matchesSignal =
      signalFilter === "all" ||
      (signalFilter === "insufficient_data" && student.knowledge_points.length === 0) ||
      student.knowledge_points.some((point) => point.review_signal === signalFilter);
    return matchesQuery && matchesSignal;
  });

  useEffect(() => {
    let active = true;
    async function load() {
      try {
        const [current, classrooms, summaries, dailyTrend, curriculumProgress] = await Promise.all([
          apiRequest<CurrentUser>("/api/v1/auth/me"),
          apiRequest<Classroom[]>("/api/v1/classrooms"),
          apiRequest<StudentLearningSummary[]>(
            `/api/v1/teacher/classrooms/${encodeURIComponent(classroomId)}/learning`,
          ),
          apiRequest<DailyLearningTrend[]>(
            `/api/v1/teacher/classrooms/${encodeURIComponent(classroomId)}/learning/trend?days=${trendDays}`,
          ),
          apiRequest<ClassroomCurriculumProgress>(
            `/api/v1/teacher/classrooms/${encodeURIComponent(classroomId)}/learning/curriculum`,
          ),
        ]);
        if (!active) return;
        setUser(current);
        setClassroom(classrooms.find((item) => item.id === classroomId) ?? null);
        setStudents(summaries);
        setTrend(dailyTrend);
        setCurriculum(curriculumProgress);
      } catch (caught) {
        if (!active) return;
        if (caught instanceof Error && caught.message.includes("登录状态")) {
          router.replace("/login");
        } else {
          setError(caught instanceof Error ? caught.message : "班级学习分析暂时无法加载。");
        }
      } finally {
        if (active) setLoading(false);
      }
    }
    void load();
    return () => {
      active = false;
    };
  }, [classroomId, router, trendDays]);

  async function toggleStudentCurriculum(studentId: string) {
    if (expandedCurriculumStudentId === studentId) {
      setExpandedCurriculumStudentId(null);
      setCurriculumDetailError("");
      return;
    }
    setExpandedCurriculumStudentId(studentId);
    setCurriculumDetailError("");
    if (studentCurriculumDetails[studentId]) return;

    setCurriculumDetailLoadingId(studentId);
    try {
      const detail = await apiRequest<StudentCurriculumDetail>(
        `/api/v1/teacher/classrooms/${encodeURIComponent(classroomId)}/learning/curriculum/students/${encodeURIComponent(studentId)}`,
      );
      setStudentCurriculumDetails((current) => ({ ...current, [studentId]: detail }));
    } catch (caught) {
      setCurriculumDetailError(
        caught instanceof Error ? caught.message : "课程明细暂时无法加载。",
      );
    } finally {
      setCurriculumDetailLoadingId(null);
    }
  }

  return (
    <main className="dashboardShell">
      <header className="dashboardTopbar">
        <Link className="brand" href="/">Hanbowei<span>OJ</span></Link>
        <Link className="quietButton" href="/classrooms">返回班级管理</Link>
      </header>

      <section className="welcomePanel">
        <p className="eyebrow">TEACHER LEARNING INSIGHTS</p>
        <h1>{classroom?.name ?? "班级学习分析"}</h1>
        <p>依据班级作业中的已完成评测记录，查看学生学习进展与值得关注的知识点。</p>
      </section>

      {loading ? <p className="loadingText">正在分析班级学习记录…</p> : null}
      {error ? <p className="formError dashboardMessage" role="alert">{error}</p> : null}

      {!loading && !error && user && classroom ? (
        <>
          <section className="dashboardCard">
            <div className="classroomHeading">
              <div>
                <h2>班级概览</h2>
                <p>{students.length} 名当前在班学生 · 数据范围为本班作业提交</p>
              </div>
              <span className="status">{classroom.status === "active" ? "正常" : "已归档"}</span>
            </div>
            <p className="cardDescription">
              系统异常和待评测记录单独统计，不参与知识点掌握信号。每位学生最多分析最近 500 条已完成评测记录。
            </p>
          </section>

          <section className="dashboardCard">
            <div className="classroomHeading">
              <div>
                <h2>课程体系完成情况</h2>
                <p>
                  按当前在班学生统计已发布课程的完成标记；未完成课程不代表未掌握，
                  完成标记也不替代课堂检查。
                </p>
              </div>
              <span className="status">
                {curriculum ? `${curriculum.active_student_count} 名学生` : "统计加载中"}
              </span>
            </div>
            {curriculum ? (
              <>
                <div className="learningPointStats">
                  <span>
                    全课程完成率：<strong>{Math.round(curriculum.completion_rate * 100)}%</strong>
                  </span>
                  <span>
                    完成标记：<strong>{curriculum.completed_lesson_marks}</strong>
                  </span>
                  <span>
                    课程总量：<strong>{curriculum.total_lesson_count}</strong>
                  </span>
                </div>
                <div className="contestSetupList">
                  {curriculum.stages.map((stage) => (
                    <div className="dashboardCard classroomCard" key={stage.stage}>
                      <div className="classroomHeading">
                        <div>
                          <h3>{stage.stage_label}</h3>
                          <p>
                            {stage.completed_lesson_marks} / {stage.total_lesson_count * curriculum.active_student_count}
                            {" "}人次课程完成 · {stage.students_completed_all_lessons} 名学生完成本级全部课程
                          </p>
                        </div>
                        <span className="status">{Math.round(stage.completion_rate * 100)}%</span>
                      </div>
                      <ul className="learningList">
                        {stage.lessons.map((lesson) => (
                          <li key={lesson.lesson_id}>
                            <div>
                              <strong>{lesson.title}</strong>
                              <small>{lesson.completed_student_count} / {curriculum.active_student_count} 名学生已标记完成</small>
                            </div>
                            <span className="status">{Math.round(lesson.completion_rate * 100)}%</span>
                          </li>
                        ))}
                      </ul>
                    </div>
                  ))}
                </div>
              </>
            ) : (
              <p className="emptyState">暂时无法读取课程完成汇总。</p>
            )}
          </section>

          <section className="dashboardCard">
            <div className="classroomHeading">
              <div>
                <h2>班级学习趋势</h2>
                <p>按 UTC 日期统计本班当前有效学生的作业提交，空白日期也会保留。</p>
              </div>
              <label>
                统计周期
                <select
                  value={trendDays}
                  onChange={(event) => setTrendDays(Number(event.target.value) as 7 | 30 | 90)}
                >
                  <option value={7}>最近 7 天</option>
                  <option value={30}>最近 30 天</option>
                  <option value={90}>最近 90 天</option>
                </select>
              </label>
            </div>
            <div className="contestSetupList">
              {trend.map((item) => (
                <div className="classroomHeading" key={item.day}>
                  <strong>{item.day}</strong>
                  <span>
                    提交 {item.total_submissions} · 已完成 {item.completed_submissions} ·
                    通过 {item.accepted_submissions} · 失败 {item.failed_submissions} ·
                    待评测 {item.pending_submissions} · 系统异常 {item.system_errors} ·
                    学生 {item.active_students} 人
                  </span>
                </div>
              ))}
            </div>
          </section>

          <section className="classroomList">
            <div className="classroomHeading">
              <h2>学生学习情况</h2>
              <span className="status">{visibleStudents.length} / {students.length} 名学生</span>
            </div>
            <div className="learningFilters">
              <label>
                搜索学生
                <input
                  type="search"
                  value={studentQuery}
                  onChange={(event) => setStudentQuery(event.target.value)}
                  placeholder="输入姓名或用户名"
                />
              </label>
              <label>
                知识点信号
                <select
                  value={signalFilter}
                  onChange={(event) =>
                    setSignalFilter(
                      event.target.value as
                        | "all"
                        | "needs_review"
                        | "insufficient_data"
                        | "steady",
                    )
                  }
                >
                  <option value="all">全部学生</option>
                  <option value="needs_review">有待复习知识点</option>
                  <option value="insufficient_data">数据不足</option>
                  <option value="steady">近期表现稳定</option>
                </select>
              </label>
            </div>
            {visibleStudents.length ? visibleStudents.map((student) => (
              <article className="dashboardCard classroomCard" key={student.student_id}>
                <div className="classroomHeading">
                  <div>
                    <h3>{student.display_name}</h3>
                    <p>{student.username}</p>
                  </div>
                  <span className="status">{student.analyzed_submission_count} 条有效评测</span>
                </div>

                <div className="learningPointStats">
                  <span>
                    课程完成：<strong>
                      {student.completed_lesson_count}/{student.total_lesson_count}
                    </strong>（{Math.round(student.lesson_completion_rate * 100)}%）
                  </span>
                  <span>总提交：<strong>{student.total_submission_count}</strong></span>
                  <span>待评测：<strong>{student.pending_submission_count}</strong></span>
                  <span>系统异常：<strong>{student.system_error_count}</strong></span>
                </div>
                <div className="classroomHeading">
                  <button
                    type="button"
                    className="quietButton"
                    onClick={() => void toggleStudentCurriculum(student.student_id)}
                  >
                    {expandedCurriculumStudentId === student.student_id ? "收起逐课进度" : "查看逐课进度"}
                  </button>
                  {curriculumDetailLoadingId === student.student_id ? (
                    <span className="smallNotice">正在加载课程明细…</span>
                  ) : null}
                </div>
                {expandedCurriculumStudentId === student.student_id ? (
                  <div className="classAssignmentList">
                    {curriculumDetailError ? (
                      <p className="formError" role="alert">{curriculumDetailError}</p>
                    ) : null}
                    {studentCurriculumDetails[student.student_id] ? (
                      <ul className="learningList">
                        {studentCurriculumDetails[student.student_id].lessons.map((lesson) => (
                          <li key={lesson.lesson_id}>
                            <div>
                              <strong>{lesson.title}</strong>
                              <small>{lesson.stage} · {lesson.lesson_id}</small>
                              {lesson.completed_at ? (
                                <small>完成标记：{new Date(lesson.completed_at).toLocaleString("zh-CN")}</small>
                              ) : null}
                            </div>
                            <span className="status">{lesson.completed ? "已完成" : "未完成"}</span>
                          </li>
                        ))}
                      </ul>
                    ) : null}
                  </div>
                ) : null}
                {student.analysis_limit_reached ? (
                  <p className="smallNotice">
                    已达到最近 500 条有效评测分析上限；提交总数仍按完整历史统计。
                  </p>
                ) : null}

                <div className="classAssignmentList">
                  <h4>知识点表现</h4>
                  {student.knowledge_points.length ? (
                    <ul className="learningList">
                      {student.knowledge_points.map((point) => (
                        <li key={point.id}>
                          <div>
                            <strong>{point.title}</strong>
                            <small>
                              {point.attempts} 次有效评测 · 通过 {point.accepted_attempts} 次 ·
                              失败 {point.failed_attempts} 次 · 失败比例 {Math.round(point.failure_rate * 100)}%
                            </small>
                            {Object.keys(point.error_types).length ? (
                              <small>
                                评测结果：{Object.entries(point.error_types)
                                  .map(([verdict, count]) => `${verdictLabels[verdict] ?? verdict} ${count} 次`)
                                  .join("、")}
                              </small>
                            ) : null}
                            {point.evidence_submission_ids.length ? (
                              <small>
                                分析依据：{point.evidence_submission_ids.map((submissionId, index) => (
                                  <span key={submissionId}>
                                    {index > 0 ? "、" : ""}
                                    <Link href={`/submissions/${encodeURIComponent(submissionId)}`}>
                                      查看评测 {index + 1}
                                    </Link>
                                  </span>
                                ))}
                              </small>
                            ) : null}
                          </div>
                          <span className="status">{reviewSignalLabels[point.review_signal]}</span>
                        </li>
                      ))}
                    </ul>
                  ) : (
                    <p className="emptyState">目前没有足够的已完成评测记录形成知识点分析。</p>
                  )}
                </div>

                <div className="classAssignmentList">
                  <h4>近期失败提交</h4>
                  {student.recent_failures.length ? (
                    <ul className="contestSetupList">
                      {student.recent_failures.map((failure) => (
                        <li key={failure.submission_id}>
                          <div>
                            <strong>{failure.problem_title}</strong>
                            <small>
                              {failure.problem_slug} · {verdictLabels[failure.status] ?? failure.status} ·
                              {failure.score} 分 · {new Date(failure.created_at).toLocaleString("zh-CN")}
                            </small>
                            {failure.knowledge_points.length ? (
                              <small>{failure.knowledge_points.join("、")}</small>
                            ) : null}
                          </div>
                          <Link
                            className="quietButton"
                            href={`/submissions/${encodeURIComponent(failure.submission_id)}`}
                          >
                            查看提交
                          </Link>
                        </li>
                      ))}
                    </ul>
                  ) : (
                    <p className="cardDescription">最近的有效评测中没有失败提交。</p>
                  )}
                </div>
              </article>
            )) : (
              <p className="emptyState">
                {students.length
                  ? "没有符合当前搜索和筛选条件的学生。"
                  : "班级目前没有在班学生，或尚未产生作业提交记录。"}
              </p>
            )}
          </section>
        </>
      ) : null}

      <footer className="dashboardFooter">
        学习信号只反映有限范围内的评测证据，不等同于对学生能力的最终判断。
      </footer>
    </main>
  );
}

"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";

import { apiRequest, getCsrfToken } from "../../lib/api";

type KnowledgePointProgress = {
  id: string;
  title: string;
  domain: string;
  difficulty: number;
  summary: string;
  attempts: number;
  accepted_attempts: number;
  failed_attempts: number;
  failure_rate: number;
  error_types: Record<string, number>;
  review_signal: "insufficient_data" | "needs_review" | "steady";
  latest_attempt_at: string;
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

type MistakeRecord = {
  id: string;
  submission_id: string;
  problem_slug: string;
  problem_title: string;
  verdict: string;
  score: number;
  submission_created_at: string;
  review_status: "needs_review" | "reviewing" | "mastered" | "dismissed";
  note: string;
  next_review_at: string | null;
  last_reviewed_at: string | null;
  created_at: string;
  updated_at: string;
  knowledge_points: string[];
};

const mistakeStatusLabels: Record<MistakeRecord["review_status"], string> = {
  needs_review: "待复习",
  reviewing: "复习中",
  mastered: "已掌握",
  dismissed: "暂不复习",
};

type MistakeReviewSummary = {
  total_count: number;
  needs_review_count: number;
  reviewing_count: number;
  mastered_count: number;
  dismissed_count: number;
  due_count: number;
  overdue_count: number;
  unscheduled_count: number;
};

type LearningProfile = {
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
  compile_error: "编译错误",
  runtime_error: "运行错误",
  time_limit_exceeded: "运行超时",
  memory_limit_exceeded: "内存超限",
};

function formatErrorTypes(errorTypes: Record<string, number>) {
  return Object.entries(errorTypes)
    .sort((left, right) => right[1] - left[1] || left[0].localeCompare(right[0]))
    .map(([status, count]) => `${verdictLabels[status] ?? status} ${count} 次`)
    .join(" · ");
}

function reviewSignalLabel(signal: KnowledgePointProgress["review_signal"]) {
  if (signal === "needs_review") return "建议复习";
  if (signal === "steady") return "当前表现稳定";
  return "数据不足，继续练习";
}

export default function LearningProfilePage() {
  const router = useRouter();
  const [profile, setProfile] = useState<LearningProfile | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [mistakes, setMistakes] = useState<MistakeRecord[]>([]);
  const [mistakeSummary, setMistakeSummary] = useState<MistakeReviewSummary | null>(null);
  const [mistakesLoading, setMistakesLoading] = useState(true);
  const [dueOnlyMistakes, setDueOnlyMistakes] = useState(false);
  const [hasMoreMistakes, setHasMoreMistakes] = useState(false);
  const [loadingMoreMistakes, setLoadingMoreMistakes] = useState(false);
  const [mistakeError, setMistakeError] = useState("");
  const [busyMistakeId, setBusyMistakeId] = useState<string | null>(null);
  const [mistakeNotes, setMistakeNotes] = useState<Record<string, string>>({});
  const [reviewDates, setReviewDates] = useState<Record<string, string>>({});

  useEffect(() => {
    let active = true;
    Promise.all([
      apiRequest<MistakeRecord[]>("/api/v1/learning/mistakes?limit=200"),
      apiRequest<MistakeReviewSummary>("/api/v1/learning/mistakes/summary"),
    ])
      .then(([records, summary]) => {
        if (!active) return;
        setMistakeSummary(summary);
        setMistakes(records);
        setHasMoreMistakes(records.length === 200);
        setMistakeNotes(Object.fromEntries(records.map((item) => [item.id, item.note])));
        setReviewDates(
          Object.fromEntries(
            records.map((item) => [item.id, item.next_review_at?.slice(0, 10) ?? ""]),
          ),
        );
      })
      .catch((caught) => {
        if (active) {
          setMistakeError(caught instanceof Error ? caught.message : "错题归档暂时无法加载。");
        }
      })
      .finally(() => {
        if (active) setMistakesLoading(false);
      });
    return () => {
      active = false;
    };
  }, []);

  async function setMistakeQueueFilter(dueOnly: boolean) {
    if (dueOnly === dueOnlyMistakes) return;
    setMistakesLoading(true);
    setMistakeError("");
    try {
      const query = dueOnly ? "?due_only=true&limit=200" : "?limit=200";
      const records = await apiRequest<MistakeRecord[]>("/api/v1/learning/mistakes" + query);
      setDueOnlyMistakes(dueOnly);
      setMistakes(records);
      setHasMoreMistakes(records.length === 200);
      setMistakeNotes((current) => ({ ...current, ...Object.fromEntries(records.map((item) => [item.id, item.note])) }));
      setReviewDates((current) => ({ ...current, ...Object.fromEntries(records.map((item) => [item.id, item.next_review_at?.slice(0, 10) ?? ""])) }));
    } catch (caught) {
      setMistakeError(caught instanceof Error ? caught.message : "切换复习队列失败。");
    } finally {
      setMistakesLoading(false);
    }
  }

  async function loadMoreMistakes() {
    if (!hasMoreMistakes || loadingMoreMistakes) return;
    setLoadingMoreMistakes(true);
    setMistakeError("");
    try {
      const records = await apiRequest<MistakeRecord[]>(
        `/api/v1/learning/mistakes?${dueOnlyMistakes ? "due_only=true&" : ""}limit=200&offset=${mistakes.length}`,
      );
      setMistakes((current) => [...current, ...records]);
      setMistakeNotes((current) => ({
        ...current,
        ...Object.fromEntries(records.map((item) => [item.id, item.note])),
      }));
      setReviewDates((current) => ({
        ...current,
        ...Object.fromEntries(
          records.map((item) => [item.id, item.next_review_at?.slice(0, 10) ?? ""]),
        ),
      }));
      setHasMoreMistakes(records.length === 200);
    } catch (caught) {
      setMistakeError(caught instanceof Error ? caught.message : "加载更多错题失败。");
    } finally {
      setLoadingMoreMistakes(false);
    }
  }

  async function refreshMistakeSummary() {
    try {
      const summary = await apiRequest<MistakeReviewSummary>("/api/v1/learning/mistakes/summary");
      setMistakeSummary(summary);
    } catch (caught) {
      setMistakeError(
        caught instanceof Error ? caught.message : "错题复习统计暂时无法刷新。",
      );
    }
  }

  async function updateMistake(
    mistakeId: string,
    patch: { review_status?: MistakeRecord["review_status"]; note?: string; next_review_at?: string | null },
  ) {
    setBusyMistakeId(mistakeId);
    setMistakeError("");
    try {
      const csrfToken = await getCsrfToken();
      const updated = await apiRequest<MistakeRecord>(
        `/api/v1/learning/mistakes/${encodeURIComponent(mistakeId)}`,
        {
          method: "PATCH",
          headers: { "Content-Type": "application/json", "X-CSRF-Token": csrfToken },
          body: JSON.stringify(patch),
        },
      );
      setMistakes((current) => dueOnlyMistakes && (updated.review_status === "mastered" || updated.review_status === "dismissed" || !updated.next_review_at || new Date(updated.next_review_at).getTime() > Date.now())
        ? current.filter((item) => item.id !== mistakeId)
        : current.map((item) => item.id === mistakeId ? updated : item));
      setMistakeNotes((current) => ({ ...current, [mistakeId]: updated.note }));
      setReviewDates((current) => ({
        ...current,
        [mistakeId]: updated.next_review_at?.slice(0, 10) ?? "",
      }));
      void refreshMistakeSummary();
    } catch (caught) {
      setMistakeError(caught instanceof Error ? caught.message : "更新错题复习记录失败。");
    } finally {
      setBusyMistakeId(null);
    }
  }

  async function deleteMistake(mistakeId: string) {
    setBusyMistakeId(mistakeId);
    setMistakeError("");
    try {
      const csrfToken = await getCsrfToken();
      await apiRequest<void>(
        `/api/v1/learning/mistakes/${encodeURIComponent(mistakeId)}`,
        { method: "DELETE", headers: { "X-CSRF-Token": csrfToken } },
      );
      setMistakes((current) => current.filter((item) => item.id !== mistakeId));
      void refreshMistakeSummary();
    } catch (caught) {
      setMistakeError(caught instanceof Error ? caught.message : "移出错题本失败。");
    } finally {
      setBusyMistakeId(null);
    }
  }

  function saveMistakeReview(item: MistakeRecord) {
    const date = reviewDates[item.id] ?? "";
    const nextReviewAt = date ? new Date(`${date}T09:00:00`).toISOString() : null;
    void updateMistake(item.id, {
      note: mistakeNotes[item.id] ?? item.note,
      next_review_at: nextReviewAt,
    });
  }

  useEffect(() => {
    let active = true;
    apiRequest<LearningProfile>("/api/v1/learning/profile")
      .then((result) => {
        if (active) setProfile(result);
      })
      .catch((caught) => {
        if (!active) return;
        if (caught instanceof Error && caught.message.includes("登录状态")) {
          router.replace("/login");
        } else {
          setError(caught instanceof Error ? caught.message : "学习档案暂时无法加载。");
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
        <Link className="quietButton" href="/dashboard">返回学习工作台</Link>
      </header>

      <section className="welcomePanel">
        <p className="eyebrow">MY LEARNING PROFILE</p>
        <h1>学习档案</h1>
        <p>这里记录已完成评测的学习表现，帮助你找到值得复习的知识点。</p>
      </section>

      {loading ? <p className="loadingText">正在整理学习记录…</p> : null}
      {error ? <p className="formError dashboardMessage" role="alert">{error}</p> : null}

      {profile ? (
        <>
          <section className="dashboardGrid">
            <article className="dashboardCard">
              <p className="eyebrow">SUBMISSIONS</p>
              <h2>{profile.total_submission_count}</h2>
              <p className="cardDescription">累计提交次数</p>
            </article>
            <article className="dashboardCard">
              <p className="eyebrow">COURSES</p>
              <h2>
                {profile.completed_lesson_count}/{profile.total_lesson_count}
              </h2>
              <p className="cardDescription">
                已完成课程 · {Math.round(profile.lesson_completion_rate * 100)}%
              </p>
              <Link href="/lessons">继续学习课程 →</Link>
            </article>
            <article className="dashboardCard">
              <p className="eyebrow">ANALYZED</p>
              <h2>{profile.analyzed_submission_count}</h2>
              <p className="cardDescription">已完成评测（分析窗口内）</p>
            </article>
            <article className="dashboardCard">
              <p className="eyebrow">PENDING</p>
              <h2>{profile.pending_submission_count}</h2>
              <p className="cardDescription">等待评测或正在评测</p>
            </article>
            <article className="dashboardCard">
              <p className="eyebrow">SYSTEM ISSUES</p>
              <h2>{profile.system_error_count}</h2>
              <p className="cardDescription">系统异常，不计入个人错误</p>
            </article>
            <article className="dashboardCard">
              <p className="eyebrow">REVIEW QUEUE</p>
              <h2>{mistakeSummary?.due_count ?? "—"}</h2>
              <p className="cardDescription">
                到期或逾期的待复习错题 · 逾期 {mistakeSummary?.overdue_count ?? "—"} 条
              </p>
              <p className="smallNotice">
                尚未安排日期 {mistakeSummary?.unscheduled_count ?? "—"} 条
              </p>
              <Link href="#mistake-archive">打开错题复习区</Link>
            </article>
          </section>

          {profile.analysis_limit_reached ? (
            <p className="emptyState" role="status">
              当前分析最近 500 次已完成评测记录；更早的记录仍保留在提交历史中。
            </p>
          ) : null}

          <section className="dashboardCard">
            <h2>知识点表现</h2>
            <p className="cardDescription">
              评测结果只反映当前练习记录，不代表能力定论。每个知识点至少有 3 次已完成评测后，才会显示复习提示。
            </p>
            {profile.knowledge_points.length ? (
              <ul className="contestSetupList learningList">
                {profile.knowledge_points.map((point) => (
                  <li key={point.id}>
                    <div>
                      <strong>{point.title}</strong>
                      <span>{point.domain} · 难度系数 {point.difficulty}</span>
                      <small>{point.summary}</small>
                    </div>
                    <div className="learningPointStats">
                      <strong>{reviewSignalLabel(point.review_signal)}</strong>
                      <span>
                        {point.attempts} 次已完成 · {point.accepted_attempts} 次通过 · {point.failed_attempts} 次未通过
                      </span>
                      <small>观察到的未通过比例：{Math.round(point.failure_rate * 100)}%</small>
                      {point.failed_attempts > 0 ? (
                        <small>
                          常见未通过类型：{formatErrorTypes(point.error_types)}
                        </small>
                      ) : null}
                    </div>
                  </li>
                ))}
              </ul>
            ) : (
              <p className="emptyState">
                目前还没有可用于知识点分析的已完成评测。完成题目评测后，这里会逐步形成学习记录。
              </p>
            )}
          </section>

          <section id="mistakes" className="dashboardCard">
            <h2>错题归档</h2>
            <div className="learningMistakeActions" role="group" aria-label="错题列表筛选">
              <button type="button" className={!dueOnlyMistakes ? "secondaryButton" : "quietButton"} aria-pressed={!dueOnlyMistakes} onClick={() => void setMistakeQueueFilter(false)}>全部错题</button>
              <button type="button" className={dueOnlyMistakes ? "secondaryButton" : "quietButton"} aria-pressed={dueOnlyMistakes} onClick={() => void setMistakeQueueFilter(true)}>仅看已到期</button>
            </div>
            <p className="cardDescription">
              这里只保存你自己的已完成失败提交。可以记录复盘思路、安排下次复习，并在真正掌握后标记完成。
            </p>
            {mistakeError ? <p className="formError" role="alert">{mistakeError}</p> : null}
            {mistakesLoading ? <p className="loadingText">正在加载错题归档…</p> : null}
            {!mistakesLoading && mistakes.length ? (
              <ul className="contestSetupList learningList">
                {mistakes.map((item) => (
                  <li key={item.id}>
                    <div>
                      <strong>{item.problem_title}</strong>
                      <span>{item.problem_slug} · {verdictLabels[item.verdict] ?? item.verdict} · {item.score} 分</span>
                      <small>
                        {item.knowledge_points.length
                          ? item.knowledge_points.join("、")
                          : "该题暂未关联知识点"}
                      </small>
                      <small>提交时间：{new Date(item.submission_created_at).toLocaleString("zh-CN")}</small>
                    </div>
                    <div className="learningPointStats">
                      <strong>{mistakeStatusLabels[item.review_status]}</strong>
                      <label>
                        复盘笔记
                        <textarea
                          rows={2}
                          maxLength={2000}
                          value={mistakeNotes[item.id] ?? item.note}
                          onChange={(event) =>
                            setMistakeNotes((current) => ({ ...current, [item.id]: event.target.value }))
                          }
                        />
                      </label>
                      <label>
                        下次复习日期
                        <input
                          type="date"
                          value={reviewDates[item.id] ?? ""}
                          onChange={(event) =>
                            setReviewDates((current) => ({ ...current, [item.id]: event.target.value }))
                          }
                        />
                      </label>
                      {item.last_reviewed_at ? (
                        <small>最近复习：{new Date(item.last_reviewed_at).toLocaleString("zh-CN")}</small>
                      ) : null}
                      <Link href={`/submissions/${encodeURIComponent(item.submission_id)}`}>查看原提交</Link>
                      <div className="learningMistakeActions">
                        <button
                          className="secondaryButton"
                          type="button"
                          disabled={busyMistakeId === item.id}
                          onClick={() => saveMistakeReview(item)}
                        >
                          保存复盘
                        </button>
                        <button
                          className="secondaryButton"
                          type="button"
                          disabled={busyMistakeId === item.id}
                          onClick={() =>
                            void updateMistake(item.id, {
                              review_status: item.review_status === "mastered" ? "needs_review" : "mastered",
                            })
                          }
                        >
                          {item.review_status === "mastered" ? "重新加入待复习" : "标记已掌握"}
                        </button>
                        <button
                          className="quietButton"
                          type="button"
                          disabled={busyMistakeId === item.id}
                          onClick={() => void deleteMistake(item.id)}
                        >
                          移出错题本
                        </button>
                      </div>
                    </div>
                  </li>
                ))}
              </ul>
            ) : null}
            {!mistakesLoading && !mistakes.length ? (
              <p className="emptyState">{dueOnlyMistakes ? "当前没有到期或逾期的待复习错题。" : "还没有归档的错题。可以在提交详情中把需要复盘的失败提交加入错题本。"}</p>
            ) : null}
            {hasMoreMistakes ? (
              <button
                className="secondaryButton"
                type="button"
                disabled={loadingMoreMistakes}
                onClick={loadMoreMistakes}
              >
                {loadingMoreMistakes ? "正在加载…" : "加载更多错题"}
              </button>
            ) : null}
          </section>

          <section className="dashboardCard">
            <h2>最近需要复盘的提交</h2>
            {profile.recent_failures.length ? (
              <ul className="contestSetupList learningList">
                {profile.recent_failures.map((failure) => (
                  <li key={failure.submission_id}>
                    <div>
                      <strong>{failure.problem_title}</strong>
                      <span>{failure.problem_slug} · {verdictLabels[failure.status] ?? failure.status}</span>
                      <small>
                        {failure.knowledge_points.length
                          ? failure.knowledge_points.join("、")
                          : "该题暂未关联知识点"}
                      </small>
                    </div>
                    <div className="learningPointStats">
                      <strong>{failure.score} 分</strong>
                      <small>{new Date(failure.created_at).toLocaleString("zh-CN")}</small>
                      <Link href={`/submissions/${encodeURIComponent(failure.submission_id)}`}>查看提交详情与复盘</Link>
                    </div>
                  </li>
                ))}
              </ul>
            ) : (
              <p className="emptyState">暂时没有需要复盘的失败提交，继续保持稳定练习。</p>
            )}
          </section>
        </>
      ) : null}
    </main>
  );
}

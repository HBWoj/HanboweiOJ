"use client";

import Link from "next/link";
import { useParams, useRouter } from "next/navigation";
import { useCallback, useEffect, useState } from "react";

import { apiRequest, getCsrfToken } from "../../../lib/api";

type MistakeRecord = {
  id: string;
  submission_id: string;
  review_status: "needs_review" | "reviewing" | "mastered" | "dismissed";
  note: string;
};

type SubmissionDetail = {
  id: string;
  problem_version_id: string;
  language: string;
  status: string;
  score: number;
  time_used_ms: number | null;
  memory_used_kb: number | null;
  created_at: string;
  judged_at: string | null;
  source_code: string;
  public_message: string | null;
  test_results: {
    test_index: number;
    status: string;
    score: number;
    time_used_ms: number | null;
    memory_used_kb: number | null;
    public_message: string | null;
  }[];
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

function displayTime(value: string | null) {
  return value ? new Date(value).toLocaleString("zh-CN") : "尚未完成";
}

export default function SubmissionDetailPage() {
  const params = useParams<{ submissionId: string }>();
  const router = useRouter();
  const submissionId = params.submissionId;
  const [submission, setSubmission] = useState<SubmissionDetail | null>(null);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [error, setError] = useState("");
  const [mistakeRecord, setMistakeRecord] = useState<MistakeRecord | null>(null);
  const [mistakeCheckedSubmissionId, setMistakeCheckedSubmissionId] = useState<string | null>(null);
  const [mistakeSaving, setMistakeSaving] = useState(false);
  const [mistakeError, setMistakeError] = useState("");

  const loadSubmission = useCallback(async () => {
    setError("");
    try {
      const result = await apiRequest<SubmissionDetail>(
        `/api/v1/submissions/${encodeURIComponent(submissionId)}`,
      );
      setSubmission(result);
    } catch (caught) {
      if (caught instanceof Error && caught.message.includes("登录状态")) {
        router.replace("/login");
      } else {
        setError(caught instanceof Error ? caught.message : "提交详情暂时无法加载。");
      }
    }
  }, [router, submissionId]);

  useEffect(() => {
    let active = true;
    apiRequest<SubmissionDetail>(
      `/api/v1/submissions/${encodeURIComponent(submissionId)}`,
    )
      .then((result) => {
        if (active) setSubmission(result);
      })
      .catch((caught: unknown) => {
        if (!active) return;
        if (caught instanceof Error && caught.message.includes("登录状态")) {
          router.replace("/login");
        } else {
          setError(caught instanceof Error ? caught.message : "提交详情暂时无法加载。");
        }
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, [router, submissionId]);

  async function refresh() {
    setRefreshing(true);
    await loadSubmission();
    setRefreshing(false);
  }

  const isPending = submission
    ? ["queued", "compiling", "judging"].includes(submission.status)
    : false;

  const isMistakeEligible = submission
    ? ["wrong_answer", "time_limit_exceeded", "memory_limit_exceeded", "runtime_error", "compile_error"].includes(submission.status)
    : false;
  const isMistakeSaved = mistakeRecord?.submission_id === submissionId;
  const mistakeLoading = isMistakeEligible && mistakeCheckedSubmissionId !== submissionId;

  useEffect(() => {
    if (!isMistakeEligible) return;
    let active = true;
    apiRequest<MistakeRecord[]>(
      `/api/v1/learning/mistakes?submission_id=${encodeURIComponent(submissionId)}&limit=1`,
    )
      .then((records) => {
        if (active) setMistakeRecord(records[0] ?? null);
      })
      .catch((caught) => {
        if (active) {
          setMistakeError(caught instanceof Error ? caught.message : "错题归档状态暂时无法加载。");
        }
      })
      .finally(() => {
        if (active) setMistakeCheckedSubmissionId(submissionId);
      });
    return () => {
      active = false;
    };
  }, [isMistakeEligible, submissionId]);

  async function saveMistake() {
    setMistakeSaving(true);
    setMistakeError("");
    try {
      const csrfToken = await getCsrfToken();
      const result = await apiRequest<MistakeRecord>(
        `/api/v1/learning/mistakes/${encodeURIComponent(submissionId)}`,
        {
          method: "PUT",
          headers: { "X-CSRF-Token": csrfToken },
        },
      );
      setMistakeRecord(result);
    } catch (caught) {
      setMistakeError(caught instanceof Error ? caught.message : "加入错题本失败，请稍后重试。");
    } finally {
      setMistakeSaving(false);
    }
  }


  // Pending submissions refresh automatically so students do not need to poll manually.
  // The interval is intentionally modest because a deployment may keep jobs queued
  // while the separately isolated Runner is not yet enabled.
  useEffect(() => {
    if (!isPending) return;
    const timer = window.setTimeout(() => {
      void loadSubmission();
    }, 10_000);
    return () => window.clearTimeout(timer);
  }, [isPending, loadSubmission, submission]);

  return (
    <main className="dashboardShell">
      <header className="dashboardTopbar">
        <Link className="brand" href="/">Hanbowei<span>OJ</span></Link>
        <Link className="quietButton" href="/learning">返回学习档案</Link>
      </header>

      <section className="welcomePanel">
        <p className="eyebrow">SUBMISSION DETAIL</p>
        <h1>提交详情</h1>
        <p className="problemVersionId">提交编号：{submissionId}</p>
      </section>

      {loading ? <p className="loadingText">正在加载提交详情…</p> : null}
      {error ? <p className="formError dashboardMessage" role="alert">{error}</p> : null}

      {submission ? (
        <>
          <section className="dashboardCard">
            <div className="contestProblemHeading">
              <div>
                <p className="eyebrow">VERDICT</p>
                <h2>{verdictLabels[submission.status] ?? submission.status}</h2>
              </div>
              <strong>{isPending ? "待评测" : `${submission.score} 分`}</strong>
            </div>
            <div className="contestMeta">
              <small>提交时间：{displayTime(submission.created_at)}</small>
              <small>评测完成：{displayTime(submission.judged_at)}</small>
              <small>语言：C++17</small>
              <small>运行时间：{submission.time_used_ms === null ? "—" : `${submission.time_used_ms} ms`}</small>
              <small>内存使用：{submission.memory_used_kb === null ? "—" : `${submission.memory_used_kb} KB`}</small>
            </div>
            {isPending ? (
              <p className="smallNotice">
                当前提交仍在队列中。隔离评测服务启用前，系统不会执行学生代码；本页面每 10 秒自动刷新状态。
              </p>
            ) : null}
            {submission.public_message ? (
              <p className="smallNotice" role="status">{submission.public_message}</p>
            ) : null}
            <button className="secondaryButton" type="button" onClick={refresh} disabled={refreshing}>
              {refreshing ? "正在刷新…" : "刷新评测状态"}
            </button>
            {isMistakeEligible ? (
              <div className="mistakeArchiveAction">
                {mistakeLoading ? <p className="smallNotice">正在检查错题归档…</p> : null}
                {isMistakeSaved && mistakeRecord ? (
                  <p className="smallNotice" role="status">
                    已加入错题本 · {mistakeRecord.review_status === "mastered" ? "已掌握" : "待复习"}
                    <Link href="/learning">前往学习档案复习</Link>
                  </p>
                ) : (
                  <button
                    className="secondaryButton"
                    type="button"
                    onClick={saveMistake}
                    disabled={mistakeSaving || mistakeLoading}
                  >
                    {mistakeSaving ? "正在加入…" : "加入错题本"}
                  </button>
                )}
                {mistakeError ? <p className="formError" role="alert">{mistakeError}</p> : null}
              </div>
            ) : null}
          </section>

          <section className="dashboardCard">
            <h2>测试点结果</h2>
            {submission.test_results.length ? (
              <div className="tableScroll">
                <table className="scoreboardTable">
                  <thead>
                    <tr>
                      <th>测试点</th>
                      <th>结果</th>
                      <th>得分</th>
                      <th>时间</th>
                      <th>内存</th>
                      <th>公开说明</th>
                    </tr>
                  </thead>
                  <tbody>
                    {submission.test_results.map((item) => (
                      <tr key={item.test_index}>
                        <td>{item.test_index}</td>
                        <td>{verdictLabels[item.status] ?? item.status}</td>
                        <td>{item.score}</td>
                        <td>{item.time_used_ms === null ? "—" : `${item.time_used_ms} ms`}</td>
                        <td>{item.memory_used_kb === null ? "—" : `${item.memory_used_kb} KB`}</td>
                        <td>{item.public_message || "—"}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            ) : (
              <p className="emptyState">
                {isPending
                  ? "评测尚未返回测试点结果。"
                  : "当前没有可展示的测试点信息；系统不会向学生公开隐藏测试数据。"}
              </p>
            )}
          </section>

          <section className="dashboardCard">
            <h2>本次提交的源代码</h2>
            <pre className="codeInput submissionSource"><code>{submission.source_code}</code></pre>
          </section>
        </>
      ) : null}

      <footer className="dashboardFooter">
        只展示经过允许公开的评测信息，不展示隐藏测试输入和标准答案。
      </footer>
    </main>
  );
}

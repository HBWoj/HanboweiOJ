"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";

import { apiRequest } from "../../lib/api";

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

type LearningProfile = {
  total_submission_count: number;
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

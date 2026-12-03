"use client";

import Link from "next/link";
import { useParams, useRouter } from "next/navigation";
import { useCallback, useEffect, useState } from "react";

import { apiRequest, getCsrfToken, type CurrentUser } from "../../../lib/api";

type Contest = {
  id: string;
  title: string;
  description: string;
  mode: "oi" | "acm" | "custom";
  status: string;
  starts_at: string;
  ends_at: string;
  is_public: boolean;
};
type ContestProblem = {
  id: string;
  problem_version_id: string;
  display_order: number;
  label: string;
  max_score: number;
  partial_score_enabled: boolean;
  slug: string;
  title: string;
  statement_md: string;
  input_format: string;
  output_format: string;
  constraints_text: string;
  samples: { input: string; output: string }[];
  time_limit_ms: number;
  memory_limit_mb: number;
};
type Standing = {
  rank: number;
  user_id: string;
  display_name: string;
  total_score: number;
  solved_count: number;
  penalty_seconds: number;
};

const starterCode = `#include <iostream>
using namespace std;

int main() {
    // 在这里编写你的程序
    return 0;
}
`;

function formatPenalty(seconds: number) {
  const hours = Math.floor(seconds / 3600);
  const minutes = Math.floor((seconds % 3600) / 60);
  const remaining = seconds % 60;
  return [hours, minutes, remaining].map((part) => String(part).padStart(2, "0")).join(":");
}

export default function ContestDetailPage() {
  const params = useParams<{ contestId: string }>();
  const router = useRouter();
  const contestId = params.contestId;
  const [contest, setContest] = useState<Contest | null>(null);
  const [user, setUser] = useState<CurrentUser | null>(null);
  const [problems, setProblems] = useState<ContestProblem[]>([]);
  const [standings, setStandings] = useState<Standing[]>([]);
  const [codeByProblem, setCodeByProblem] = useState<Record<string, string>>({});
  const [registered, setRegistered] = useState(false);
  const [loading, setLoading] = useState(true);
  const [registering, setRegistering] = useState(false);
  const [submittingProblem, setSubmittingProblem] = useState("");
  const [error, setError] = useState("");
  const [problemNotice, setProblemNotice] = useState("");
  const [notice, setNotice] = useState("");

  const loadContestData = useCallback(async () => {
    const [contests, currentUser] = await Promise.all([
      apiRequest<Contest[]>("/api/v1/contests"),
      apiRequest<CurrentUser>("/api/v1/auth/me"),
    ]);
    setUser(currentUser);
    const current = contests.find((item) => item.id === contestId);
    if (!current) throw new Error("比赛不存在，或你没有查看权限。");
    setContest(current);

    try {
      const rows = await apiRequest<Standing[]>(`/api/v1/contests/${contestId}/leaderboard`);
      setStandings(rows);
      setRegistered(true);
    } catch {
      setStandings([]);
      setRegistered(false);
    }

    try {
      const items = await apiRequest<ContestProblem[]>(`/api/v1/contests/${contestId}/problems`);
      setProblems(items);
      setProblemNotice("");
    } catch (caught) {
      setProblems([]);
      if (caught instanceof Error && caught.message.includes("not available")) {
        setProblemNotice("比赛开始后，题目和题面会自动开放。");
      } else {
        setProblemNotice("报名成功后，比赛开始时即可查看题目。");
      }
    }
  }, [contestId]);

  useEffect(() => {
    let active = true;
    async function load() {
      try {
        const [contests, currentUser] = await Promise.all([
          apiRequest<Contest[]>("/api/v1/contests"),
          apiRequest<CurrentUser>("/api/v1/auth/me"),
        ]);
        const current = contests.find((item) => item.id === contestId);
        if (!current) throw new Error("比赛不存在，或你没有查看权限。");
        if (active) {
          setContest(current);
          setUser(currentUser);
        }

        let rows: Standing[] = [];
        let hasRegistered = false;
        try {
          rows = await apiRequest<Standing[]>(`/api/v1/contests/${contestId}/leaderboard`);
          hasRegistered = true;
        } catch {
          // An unregistered student cannot see the scoreboard.
        }
        if (active) {
          setStandings(rows);
          setRegistered(hasRegistered);
        }

        let items: ContestProblem[] = [];
        let message = "";
        try {
          items = await apiRequest<ContestProblem[]>(`/api/v1/contests/${contestId}/problems`);
        } catch (caught) {
          message =
            caught instanceof Error && caught.message.includes("not available")
              ? "比赛开始后，题目和题面会自动开放。"
              : "报名成功后，比赛开始时即可查看题目。";
        }
        if (active) {
          setProblems(items);
          setProblemNotice(message);
        }
      } catch (caught) {
        if (!active) return;
        if (caught instanceof Error && caught.message.includes("登录状态")) {
          router.replace("/login");
        } else {
          setError(caught instanceof Error ? caught.message : "比赛暂时无法打开。");
        }
      } finally {
        if (active) setLoading(false);
      }
    }
    void load();
    return () => {
      active = false;
    };
  }, [contestId, router]);

  async function handleRegister() {
    setError("");
    setNotice("");
    setRegistering(true);
    try {
      const csrfToken = await getCsrfToken();
      await apiRequest<{ status: string }>(`/api/v1/contests/${contestId}/register`, {
        method: "POST",
        headers: { "X-CSRF-Token": csrfToken },
      });
      setRegistered(true);
      setNotice("报名成功。请在比赛开始后进入题目列表。");
      await loadContestData();
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "报名失败。");
    } finally {
      setRegistering(false);
    }
  }

  async function handleSubmit(problem: ContestProblem) {
    setError("");
    setNotice("");
    setSubmittingProblem(problem.problem_version_id);
    try {
      const csrfToken = await getCsrfToken();
      const sourceCode = codeByProblem[problem.problem_version_id] ?? starterCode;
      const result = await apiRequest<{ id: string; status: string }>("/api/v1/submissions", {
        method: "POST",
        headers: { "X-CSRF-Token": csrfToken },
        body: JSON.stringify({
          problem_version_id: problem.problem_version_id,
          contest_id: contestId,
          source_code: sourceCode,
          language: "cpp17",
        }),
      });
      setNotice(`题目 ${problem.label} 已提交，提交编号：${result.id}。`);
      await loadContestData();
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "提交失败。");
    } finally {
      setSubmittingProblem("");
    }
  }

  return (
    <main className="dashboardShell">
      <header className="dashboardTopbar">
        <Link className="brand" href="/">Hanbowei<span>OJ</span></Link>
        <Link className="quietButton" href="/contests">返回比赛列表</Link>
      </header>
      {loading ? <p className="loadingText">正在加载比赛…</p> : null}
      {error ? <p className="formError dashboardMessage" role="alert">{error}</p> : null}
      {notice ? <p className="formNotice dashboardMessage" role="status">{notice}</p> : null}
      {contest ? (
        <>
          <section className="welcomePanel">
            <p className="eyebrow">CONTEST · {contest.mode.toUpperCase()}</p>
            <h1>{contest.title}</h1>
            <p>{contest.description}</p>
            <p>
              比赛时间：{new Date(contest.starts_at).toLocaleString("zh-CN")} —{" "}
              {new Date(contest.ends_at).toLocaleString("zh-CN")}
            </p>
          </section>

          {!registered && contest.is_public && contest.status === "scheduled" ? (
            <section className="dashboardCard contestRegister">
              <h2>参加本场比赛</h2>
              <p className="cardDescription">报名后，比赛开始时即可查看题目并提交程序。</p>
              <button className="secondaryButton" type="button" onClick={handleRegister} disabled={registering}>
                {registering ? "正在报名…" : "报名参赛"}
              </button>
            </section>
          ) : null}

          {problemNotice ? <p className="emptyState">{problemNotice}</p> : null}
          {problems.length ? (
            <section className="contestProblems">
              <h2>比赛题目</h2>
              {problems.map((problem) => (
                <article className="dashboardCard contestProblemCard" key={problem.id}>
                  <div className="contestProblemHeading">
                    <span className="contestProblemLabel">{problem.label}</span>
                    <div>
                      <h3>{problem.title}</h3>
                      <small>{problem.max_score} 分 · {problem.time_limit_ms} ms · {problem.memory_limit_mb} MB</small>
                    </div>
                  </div>
                  <section className="lessonPanel">
                    <h3>题目描述</h3>
                    <p className="problemText">{problem.statement_md}</p>
                  </section>
                  <div className="problemFormats">
                    <section className="lessonPanel"><h3>输入格式</h3><p>{problem.input_format}</p></section>
                    <section className="lessonPanel"><h3>输出格式</h3><p>{problem.output_format}</p></section>
                    <section className="lessonPanel"><h3>数据范围</h3><p>{problem.constraints_text}</p></section>
                  </div>
                  {problem.samples.map((sample, index) => (
                    <div className="sampleIO" key={index}>
                      <div><strong>样例输入</strong><pre>{sample.input}</pre></div>
                      <div><strong>样例输出</strong><pre>{sample.output}</pre></div>
                    </div>
                  ))}
                  {user?.role === "student" && registered && contest.status === "running" ? (
                    <form className="compactForm" onSubmit={(event) => { event.preventDefault(); void handleSubmit(problem); }}>
                      <label htmlFor={`code-${problem.id}`}>C++17 源代码</label>
                      <textarea
                        id={`code-${problem.id}`}
                        className="codeInput"
                        value={codeByProblem[problem.problem_version_id] ?? starterCode}
                        onChange={(event) => setCodeByProblem((current) => ({
                          ...current,
                          [problem.problem_version_id]: event.target.value,
                        }))}
                        maxLength={65536}
                        spellCheck={false}
                      />
                      <button
                        className="secondaryButton"
                        type="submit"
                        disabled={submittingProblem === problem.problem_version_id}
                      >
                        {submittingProblem === problem.problem_version_id ? "正在提交…" : `提交题目 ${problem.label}`}
                      </button>
                    </form>
                  ) : null}
                </article>
              ))}
            </section>
          ) : null}

          <section className="dashboardCard leaderboardCard">
            <p className="eyebrow">LIVE SCOREBOARD</p>
            <h2>实时排行榜</h2>
            {standings.length ? (
              <div className="tableScroll">
                <table className="scoreboardTable">
                  <thead><tr><th>排名</th><th>选手</th><th>总分</th><th>通过题数</th><th>罚时</th></tr></thead>
                  <tbody>
                    {standings.map((row) => (
                      <tr key={row.user_id}>
                        <td>{row.rank}</td>
                        <td>{row.display_name}</td>
                        <td>{row.total_score}</td>
                        <td>{row.solved_count}</td>
                        <td>{formatPenalty(row.penalty_seconds)}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            ) : (
              <p className="cardDescription">报名后可查看排行榜。比赛成绩会随评测结果更新。</p>
            )}
          </section>
        </>
      ) : null}
      <footer className="dashboardFooter">比赛中保持冷静，赛后认真复盘。</footer>
    </main>
  );
}

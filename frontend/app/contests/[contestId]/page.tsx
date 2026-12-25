"use client";

import Link from "next/link";
import { useParams, useRouter } from "next/navigation";
import { useCallback, useEffect, useState } from "react";
import type { FormEvent } from "react";

import { apiRequest, getCsrfToken, type CurrentUser } from "../../../lib/api";

type Contest = {
  id: string;
  created_by: string;
  title: string;
  description: string;
  mode: "oi" | "acm" | "custom";
  scoring_version: string;
  status: string;
  starts_at: string;
  ends_at: string;
  is_public: boolean;
};
type ClassroomOption = {
  id: string;
  name: string;
  student_count: number;
};
type ContestParticipant = {
  user_id: string;
  display_name: string;
  username: string;
  status: string;
  registered_at: string;
  disqualified_by: string | null;
  disqualified_by_name: string | null;
  disqualified_at: string | null;
  disqualification_reason: string | null;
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
  display_name: string;
  total_score: number;
  solved_count: number;
  penalty_seconds: number;
  problem_scores: {
    contest_problem_id: string;
    label: string;
    score: number;
    max_score: number;
    solved: boolean;
    attempts: number;
    penalty_seconds: number;
  }[];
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

function formatCountdown(milliseconds: number) {
  const totalSeconds = Math.max(0, Math.floor(milliseconds / 1000));
  const days = Math.floor(totalSeconds / 86_400);
  const hours = Math.floor((totalSeconds % 86_400) / 3600);
  const minutes = Math.floor((totalSeconds % 3600) / 60);
  const seconds = totalSeconds % 60;
  const clock = [hours, minutes, seconds]
    .map((part) => String(part).padStart(2, "0"))
    .join(":");
  return days > 0 ? `${days}天 ${clock}` : clock;
}

export default function ContestDetailPage() {
  const params = useParams<{ contestId: string }>();
  const router = useRouter();
  const contestId = params.contestId;
  const [contest, setContest] = useState<Contest | null>(null);
  const [user, setUser] = useState<CurrentUser | null>(null);
  const [problems, setProblems] = useState<ContestProblem[]>([]);
  const [standings, setStandings] = useState<Standing[]>([]);
  const [classrooms, setClassrooms] = useState<ClassroomOption[]>([]);
  const [participants, setParticipants] = useState<ContestParticipant[]>([]);
  const [disqualificationTarget, setDisqualificationTarget] = useState("");
  const [disqualificationReason, setDisqualificationReason] = useState("");
  const [disqualifying, setDisqualifying] = useState(false);
  const [selectedClassroomId, setSelectedClassroomId] = useState("");
  const [invitingClassroom, setInvitingClassroom] = useState(false);
  const [codeByProblem, setCodeByProblem] = useState<Record<string, string>>({});
  const [registered, setRegistered] = useState(false);
  const [problemVersionId, setProblemVersionId] = useState("");
  const [problemLabel, setProblemLabel] = useState("");
  const [problemOrder, setProblemOrder] = useState("1");
  const [problemMaxScore, setProblemMaxScore] = useState("100");
  const [partialScoreEnabled, setPartialScoreEnabled] = useState(true);
  const [addingProblem, setAddingProblem] = useState(false);
  const [scheduling, setScheduling] = useState(false);
  const [loading, setLoading] = useState(true);
  const [registering, setRegistering] = useState(false);
  const [submittingProblem, setSubmittingProblem] = useState("");
  const [error, setError] = useState("");
  const [problemNotice, setProblemNotice] = useState("");
  const [notice, setNotice] = useState("");
  const [now, setNow] = useState<number | null>(null);

  const loadContestData = useCallback(async () => {
    const [contests, currentUser] = await Promise.all([
      apiRequest<Contest[]>("/api/v1/contests"),
      apiRequest<CurrentUser>("/api/v1/auth/me"),
    ]);
    setUser(currentUser);
    const current = contests.find((item) => item.id === contestId);
    if (!current) throw new Error("比赛不存在，或你没有查看权限。");
    setContest(current);
    const ownsContest = currentUser.role === "admin" || current.created_by === currentUser.id;
    if (ownsContest) {
      try {
        setParticipants(
          await apiRequest<ContestParticipant[]>(`/api/v1/contests/${contestId}/participants`),
        );
      } catch {
        setParticipants([]);
      }
    } else {
      setParticipants([]);
    }
    if (currentUser.role !== "student") {
      try {
        setClassrooms(await apiRequest<ClassroomOption[]>("/api/v1/classrooms"));
      } catch {
        setClassrooms([]);
      }
    }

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
          setNow(Date.now());
        }

        let availableClassrooms: ClassroomOption[] = [];
        if (currentUser.role !== "student") {
          try {
            availableClassrooms = await apiRequest<ClassroomOption[]>("/api/v1/classrooms");
          } catch {
            availableClassrooms = [];
          }
        }
        if (active) setClassrooms(availableClassrooms);

        let participantRows: ContestParticipant[] = [];
        if (currentUser.role === "admin" || current.created_by === currentUser.id) {
          try {
            participantRows = await apiRequest<ContestParticipant[]>(
              `/api/v1/contests/${contestId}/participants`,
            );
          } catch {
            participantRows = [];
          }
        }
        if (active) setParticipants(participantRows);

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


  const contestPhase =
    !contest || now === null
      ? "loading"
      : contest.status === "draft"
        ? "draft"
        : now < new Date(contest.starts_at).getTime()
          ? "upcoming"
          : now < new Date(contest.ends_at).getTime()
            ? "running"
            : "ended";

  const contestStartsAt = contest?.starts_at;
  const contestEndsAt = contest?.ends_at;
  const contestStatus = contest?.status;

  useEffect(() => {
    if (!contestStartsAt || !contestEndsAt || contestStatus === "draft") return;
    const startsAt = new Date(contestStartsAt).getTime();
    const endsAt = new Date(contestEndsAt).getTime();
    const initialTime = Date.now();
    let previousPhase =
      initialTime < startsAt ? "upcoming" : initialTime < endsAt ? "running" : "ended";
    const timer = window.setInterval(() => {
      const currentTime = Date.now();
      setNow(currentTime);
      const nextPhase =
        currentTime < startsAt ? "upcoming" : currentTime < endsAt ? "running" : "ended";
      if (nextPhase !== previousPhase) {
        previousPhase = nextPhase;
        if (nextPhase === "running" || nextPhase === "ended") {
          void loadContestData();
        }
      }
    }, 1000);
    return () => window.clearInterval(timer);
  }, [contestStartsAt, contestEndsAt, contestStatus, loadContestData]);

  const isOwner = Boolean(
    contest && user && (user.role === "admin" || user.id === contest.created_by),
  );

  async function addProblem(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");
    setNotice("");
    setAddingProblem(true);
    try {
      const csrfToken = await getCsrfToken();
      await apiRequest<ContestProblem>(`/api/v1/contests/${contestId}/problems`, {
        method: "POST",
        headers: { "X-CSRF-Token": csrfToken },
        body: JSON.stringify({
          problem_version_id: problemVersionId,
          display_order: Number(problemOrder),
          label: problemLabel,
          max_score: Number(problemMaxScore),
          partial_score_enabled: contest?.mode === "acm" ? false : partialScoreEnabled,
        }),
      });
      setProblemVersionId("");
      setProblemLabel("");
      setNotice("题目已加入比赛。");
      await loadContestData();
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "添加比赛题目失败。");
    } finally {
      setAddingProblem(false);
    }
  }

  async function scheduleContest() {
    setError("");
    setNotice("");
    setScheduling(true);
    try {
      const csrfToken = await getCsrfToken();
      await apiRequest<{ status: string }>(`/api/v1/contests/${contestId}/schedule`, {
        method: "POST",
        headers: { "X-CSRF-Token": csrfToken },
      });
      setNotice("比赛已安排。到达开始时间后将自动进入比赛状态。");
      await loadContestData();
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "安排比赛失败。");
    } finally {
      setScheduling(false);
    }
  }

  async function inviteClassroom(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!selectedClassroomId) return;
    setError("");
    setNotice("");
    setInvitingClassroom(true);
    try {
      const csrfToken = await getCsrfToken();
      const result = await apiRequest<{
        invited_count: number;
        already_registered_count: number;
        disqualified_count: number;
      }>(`/api/v1/contests/${contestId}/classrooms`, {
        method: "POST",
        headers: { "X-CSRF-Token": csrfToken },
        body: JSON.stringify({ classroom_id: selectedClassroomId }),
      });
      setNotice(
        `本次新增 ${result.invited_count} 人，已有 ${result.already_registered_count} 人报名，${result.disqualified_count} 人因比赛资格状态未变更。`,
      );
      await loadContestData();
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "邀请班级参赛失败。");
    } finally {
      setInvitingClassroom(false);
    }
  }

  async function handleDisqualify(studentId: string) {
    setError("");
    setNotice("");
    setDisqualifying(true);
    try {
      const csrfToken = await getCsrfToken();
      await apiRequest<{ status: string }>(
        `/api/v1/contests/${contestId}/participants/${studentId}/disqualify`,
        {
          method: "POST",
          headers: { "X-CSRF-Token": csrfToken },
          body: JSON.stringify({ reason: disqualificationReason }),
        },
      );
      setDisqualificationTarget("");
      setDisqualificationReason("");
      setNotice("已记录取消参赛资格的操作及原因。");
      await loadContestData();
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "取消参赛资格失败。");
    } finally {
      setDisqualifying(false);
    }
  }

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
      setNotice(`题目 ${problem.label} 已保存并进入等待队列，提交编号：${result.id}。当前不会执行代码。`);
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
            <p className="muted">计分规则版本：{contest.scoring_version}</p>
            <h1>{contest.title}</h1>
            <p>{contest.description}</p>
            <p>
              比赛时间：{new Date(contest.starts_at).toLocaleString("zh-CN")} —{" "}
              {new Date(contest.ends_at).toLocaleString("zh-CN")}
            </p>
            {now !== null ? (
              <p className="contestCountdown" role="timer" aria-live="off">
                {contestPhase === "draft"
                  ? "比赛尚未安排"
                  : contestPhase === "upcoming"
                    ? `距离开始：${formatCountdown(new Date(contest.starts_at).getTime() - now)}`
                    : contestPhase === "running"
                      ? `距离结束：${formatCountdown(new Date(contest.ends_at).getTime() - now)}`
                      : "比赛已结束"}
              </p>
            ) : null}
          </section>

          {isOwner && contest.status === "draft" ? (
            <section className="dashboardCard contestBuilder">
              <p className="eyebrow">CONTEST SETUP</p>
              <h2>比赛题目配置</h2>
              <p className="cardDescription">添加已发布的题目版本。题目版本会固定在本场比赛中，之后的题目修订不会改变本场题面。</p>
              <form className="compactForm" onSubmit={addProblem}>
                <label htmlFor="contestProblemVersion">题目版本 ID</label>
                <input id="contestProblemVersion" value={problemVersionId} onChange={(event) => setProblemVersionId(event.target.value)} required />
                <div className="dateFields">
                  <div>
                    <label htmlFor="contestProblemLabel">题目编号</label>
                    <input id="contestProblemLabel" value={problemLabel} onChange={(event) => setProblemLabel(event.target.value.toUpperCase())} maxLength={8} placeholder="A" required />
                  </div>
                  <div>
                    <label htmlFor="contestProblemOrder">显示顺序</label>
                    <input id="contestProblemOrder" type="number" min="1" value={problemOrder} onChange={(event) => setProblemOrder(event.target.value)} required />
                  </div>
                </div>
                <div className="dateFields">
                  <div>
                    <label htmlFor="contestProblemScore">题目满分</label>
                    <input id="contestProblemScore" type="number" min="1" value={problemMaxScore} onChange={(event) => setProblemMaxScore(event.target.value)} required />
                  </div>
                  {contest.mode === "oi" ? (
                    <label className="checkboxLabel">
                      <input type="checkbox" checked={partialScoreEnabled} onChange={(event) => setPartialScoreEnabled(event.target.checked)} />
                      允许部分分
                    </label>
                  ) : null}
                </div>
                <button className="secondaryButton" type="submit" disabled={addingProblem}>
                  {addingProblem ? "正在添加…" : "添加题目"}
                </button>
              </form>
              {problems.length ? (
                <ul className="contestSetupList">
                  {problems.map((problem) => (
                    <li key={problem.id}><strong>{problem.label}</strong><span>{problem.title}</span><small>{problem.max_score} 分</small></li>
                  ))}
                </ul>
              ) : <p className="cardDescription">请至少添加一道题目后再安排比赛。</p>}
              <button className="secondaryButton" type="button" onClick={scheduleContest} disabled={scheduling || problems.length === 0}>
                {scheduling ? "正在安排…" : "安排比赛"}
              </button>
            </section>
          ) : null}

          {isOwner && ["draft", "scheduled"].includes(contest.status) ? (
            <section className="dashboardCard contestRegister">
              <h2>按班级邀请参赛</h2>
              {classrooms.length ? (
                <form className="compactForm" onSubmit={inviteClassroom}>
                  <label htmlFor="contestClassroom">选择你管理的班级</label>
                  <select
                    id="contestClassroom"
                    value={selectedClassroomId}
                    onChange={(event) => setSelectedClassroomId(event.target.value)}
                    required
                  >
                    <option value="">请选择班级</option>
                    {classrooms.map((classroom) => (
                      <option key={classroom.id} value={classroom.id}>
                        {classroom.name}（{classroom.student_count} 人）
                      </option>
                    ))}
                  </select>
                  <button
                    className="secondaryButton"
                    type="submit"
                    disabled={invitingClassroom || !selectedClassroomId}
                  >
                    {invitingClassroom ? "正在邀请…" : "邀请整个班级"}
                  </button>
                </form>
              ) : (
                <p className="cardDescription">
                  暂无可邀请的班级，请先在<Link href="/classrooms">班级管理</Link>中创建班级。
                </p>
              )}
            </section>
          ) : null}

          {isOwner ? (
            <section className="dashboardCard contestRegister">
              <h2>参赛名单（{participants.length} 人）</h2>
              {participants.length ? (
                <ul className="contestSetupList">
                  {participants.map((participant) => (
                    <li key={participant.user_id}>
                      <strong>{participant.display_name}</strong>
                      <span>{participant.username}</span>
                      <small>
                        {participant.status === "registered"
                          ? "已报名"
                          : participant.status === "withdrawn"
                            ? "已退出"
                            : participant.status === "disqualified"
                              ? "已取消资格"
                              : participant.status}
                        {" · "}
                        {new Date(participant.registered_at).toLocaleString("zh-CN")}
                      </small>
                      {participant.status === "disqualified" && participant.disqualification_reason ? (
                        <small>
                          取消原因：{participant.disqualification_reason}
                          {participant.disqualified_by_name ? ` · 操作人：${participant.disqualified_by_name}` : ""}
                          {participant.disqualified_at ? ` · ${new Date(participant.disqualified_at).toLocaleString("zh-CN")}` : ""}
                        </small>
                      ) : null}
                      {participant.status === "registered" ? (
                        <div className="contestModeration">
                          {disqualificationTarget === participant.user_id ? (
                            <form
                              className="compactForm"
                              onSubmit={(event) => {
                                event.preventDefault();
                                void handleDisqualify(participant.user_id);
                              }}
                            >
                              <label htmlFor={`disqualification-${participant.user_id}`}>取消资格原因</label>
                              <input
                                id={`disqualification-${participant.user_id}`}
                                value={disqualificationReason}
                                onChange={(event) => setDisqualificationReason(event.target.value)}
                                minLength={3}
                                maxLength={500}
                                required
                              />
                              <div className="learningActions">
                                <button className="secondaryButton" type="submit" disabled={disqualifying}>
                                  {disqualifying ? "正在提交…" : "确认取消资格"}
                                </button>
                                <button className="quietButton" type="button" onClick={() => setDisqualificationTarget("")}>
                                  取消
                                </button>
                              </div>
                            </form>
                          ) : (
                            <button
                              className="quietButton"
                              type="button"
                              onClick={() => {
                                setDisqualificationTarget(participant.user_id);
                                setDisqualificationReason("");
                              }}
                            >
                              取消参赛资格
                            </button>
                          )}
                        </div>
                      ) : null}
                    </li>
                  ))}
                </ul>
              ) : (
                <p className="cardDescription">目前还没有学生报名或受邀参赛。</p>
              )}
            </section>
          ) : null}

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
                      <p className="smallNotice">
                        当前独立评测 Runner 尚未通过安全验收。提交只会保存并排队，不会编译或运行代码，排行榜不会产生真实评测成绩。
                      </p>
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
                  <thead>
                    <tr>
                      <th>排名</th>
                      <th>选手</th>
                      <th>总分</th>
                      <th>通过题数</th>
                      <th>罚时</th>
                      {problems.map((problem) => <th key={problem.id}>{problem.label}</th>)}
                    </tr>
                  </thead>
                  <tbody>
                    {standings.map((row) => (
                      <tr key={row.rank}>
                        <td>{row.rank}</td>
                        <td>{row.display_name}</td>
                        <td>{row.total_score}</td>
                        <td>{row.solved_count}</td>
                        <td>{formatPenalty(row.penalty_seconds)}</td>
                        {problems.map((problem) => {
                          const result = row.problem_scores.find(
                            (item) => item.contest_problem_id === problem.id,
                          );
                          return (
                            <td key={problem.id} title={result ? `${result.attempts} 次提交` : "暂无提交"}>
                              {result ? `${result.score}/${result.max_score}` : "0"}
                            </td>
                          );
                        })}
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

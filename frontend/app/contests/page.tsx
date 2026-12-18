"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import type { FormEvent } from "react";

import { apiRequest, getCsrfToken, type CurrentUser } from "../../lib/api";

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

function modeLabel(mode: Contest["mode"]) {
  return { oi: "OI 计分", acm: "ACM/ICPC 计分", custom: "自定义计分" }[mode];
}

function statusLabel(status: string) {
  const labels: Record<string, string> = {
    draft: "草稿",
    scheduled: "即将开始",
    running: "比赛进行中",
    ended: "已结束",
    cancelled: "已取消",
  };
  return labels[status] ?? status;
}

export default function ContestsPage() {
  const router = useRouter();
  const [contests, setContests] = useState<Contest[]>([]);
  const [user, setUser] = useState<CurrentUser | null>(null);
  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");
  const [mode, setMode] = useState<"oi" | "acm" | "custom">("oi");
  const [startsAt, setStartsAt] = useState("");
  const [endsAt, setEndsAt] = useState("");
  const [penaltyMinutes, setPenaltyMinutes] = useState("20");
  const [freezeMinutes, setFreezeMinutes] = useState("0");
  const [isPublic, setIsPublic] = useState(true);
  const [creating, setCreating] = useState(false);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;
    Promise.all([
      apiRequest<Contest[]>("/api/v1/contests"),
      apiRequest<CurrentUser>("/api/v1/auth/me"),
    ])
      .then(([items, currentUser]) => {
        if (active) {
          setContests(items);
          setUser(currentUser);
        }
      })
      .catch((caught: unknown) => {
        if (!active) return;
        if (caught instanceof Error && caught.message.includes("登录状态")) {
          router.replace("/login");
        } else {
          setError(caught instanceof Error ? caught.message : "比赛列表暂时无法加载。");
        }
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, [router]);

  async function createContest(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");
    setCreating(true);
    try {
      const csrfToken = await getCsrfToken();
      const created = await apiRequest<Contest>("/api/v1/contests", {
        method: "POST",
        headers: { "X-CSRF-Token": csrfToken },
        body: JSON.stringify({
          title,
          description,
          mode,
          starts_at: new Date(startsAt).toISOString(),
          ends_at: new Date(endsAt).toISOString(),
          penalty_minutes: Number(penaltyMinutes),
          freeze_minutes: Number(freezeMinutes),
          is_public: isPublic,
          scoring_config: mode === "custom" ? { rank_by: ["total_score", "penalty_seconds"] } : {},
        }),
      });
      router.push(`/contests/${created.id}`);
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "创建比赛失败。");
    } finally {
      setCreating(false);
    }
  }

  return (
    <main className="dashboardShell">
      <header className="dashboardTopbar">
        <Link className="brand" href="/">Hanbowei<span>OJ</span></Link>
        <Link className="quietButton" href="/dashboard">返回工作台</Link>
      </header>
      <section className="welcomePanel">
        <p className="eyebrow">CONTEST CENTER</p>
        <h1>在线竞赛</h1>
        <p>参加日常训练赛和模拟赛，在真实计分规则下积累竞赛经验。</p>
      </section>
      {user && (user.role === "teacher" || user.role === "admin") ? (
        <section className="dashboardCard contestCreateCard">
          <p className="eyebrow">CREATE CONTEST</p>
          <h2>创建比赛</h2>
          <form className="compactForm contestCreateForm" onSubmit={createContest}>
            <label htmlFor="contestTitle">比赛名称</label>
            <input id="contestTitle" value={title} onChange={(event) => setTitle(event.target.value)} maxLength={200} required />
            <label htmlFor="contestDescription">比赛说明</label>
            <textarea id="contestDescription" value={description} onChange={(event) => setDescription(event.target.value)} rows={2} />
            <label htmlFor="contestMode">计分模式</label>
            <select id="contestMode" value={mode} onChange={(event) => setMode(event.target.value as "oi" | "acm" | "custom")}>
              <option value="oi">OI 计分</option>
              <option value="acm">ACM/ICPC 计分</option>
              <option value="custom">自定义计分</option>
            </select>
            <div className="dateFields">
              <div>
                <label htmlFor="contestStarts">开始时间</label>
                <input id="contestStarts" type="datetime-local" value={startsAt} onChange={(event) => setStartsAt(event.target.value)} required />
              </div>
              <div>
                <label htmlFor="contestEnds">结束时间</label>
                <input id="contestEnds" type="datetime-local" value={endsAt} onChange={(event) => setEndsAt(event.target.value)} required />
              </div>
            </div>
            <div className="dateFields">
              <div>
                <label htmlFor="contestPenalty">每次错误罚时（分钟）</label>
                <input id="contestPenalty" type="number" min="0" max="240" value={penaltyMinutes} onChange={(event) => setPenaltyMinutes(event.target.value)} />
              </div>
              <div>
                <label htmlFor="contestFreeze">封榜时长（分钟）</label>
                <input id="contestFreeze" type="number" min="0" max="1440" value={freezeMinutes} onChange={(event) => setFreezeMinutes(event.target.value)} />
              </div>
            </div>
            <label className="checkboxLabel">
              <input type="checkbox" checked={isPublic} onChange={(event) => setIsPublic(event.target.checked)} />
              公开比赛
            </label>
            <button className="secondaryButton" type="submit" disabled={creating}>
              {creating ? "正在创建…" : "创建比赛并配置题目"}
            </button>
          </form>
        </section>
      ) : null}
      {loading ? <p className="loadingText">正在加载比赛…</p> : null}
      {error ? <p className="formError dashboardMessage" role="alert">{error}</p> : null}
      {!loading && !error ? (
        contests.length ? (
          <section className="dashboardGrid">
            {contests.map((contest) => (
              <article className="dashboardCard" key={contest.id}>
                <p className="eyebrow">{modeLabel(contest.mode)}</p>
                <h2>{contest.title}</h2>
                <p className="cardDescription">{contest.description || "暂无比赛说明。"}</p>
                <div className="contestMeta">
                  <span className="status">{statusLabel(contest.status)}</span>
                  <small>开始：{new Date(contest.starts_at).toLocaleString("zh-CN")}</small>
                  <small>结束：{new Date(contest.ends_at).toLocaleString("zh-CN")}</small>
                </div>
                <Link className="secondaryButton problemOpen" href={`/contests/${contest.id}`}>
                  进入比赛
                </Link>
              </article>
            ))}
          </section>
        ) : (
          <p className="emptyState">暂时没有公开比赛。老师创建并发布比赛后，会显示在这里。</p>
        )
      ) : null}
      <footer className="dashboardFooter">认真训练，稳定发挥，赛后复盘每一道题。</footer>
    </main>
  );
}

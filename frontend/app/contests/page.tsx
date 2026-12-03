"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";

import { apiRequest } from "../../lib/api";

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
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;
    apiRequest<Contest[]>("/api/v1/contests")
      .then((items) => {
        if (active) setContests(items);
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

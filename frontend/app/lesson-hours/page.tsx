"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useCallback, useEffect, useState } from "react";
import type { FormEvent } from "react";

import { apiRequest, getCsrfToken, type CurrentUser } from "../../lib/api";

type LessonHours = {
  student_id: string;
  account_id: string | null;
  balance_units: number;
  unit: "minute";
  packages: Array<{
    id: string;
    title: string;
    total_units: number;
    source_type: string;
    expires_at: string | null;
  }>;
  ledger: Array<{
    id: string;
    delta_units: number;
    balance_before_units: number;
    balance_after_units: number;
    entry_type: string;
    reason: string;
    created_at: string;
  }>;
};

function displayUnits(minutes: number) {
  const hours = minutes / 60;
  return Number.isInteger(hours) ? String(hours) : hours.toFixed(2);
}

function dateLabel(value: string | null) {
  if (!value) return "长期有效";
  return new Intl.DateTimeFormat("zh-CN", { dateStyle: "medium" }).format(new Date(value));
}

export default function LessonHoursPage() {
  const router = useRouter();
  const [user, setUser] = useState<CurrentUser | null>(null);
  const [studentId, setStudentId] = useState("");
  const [data, setData] = useState<LessonHours | null>(null);
  const [title, setTitle] = useState("常规课程课时包");
  const [hours, setHours] = useState("10");
  const [sourceType, setSourceType] = useState<"purchase_record" | "gift" | "adjustment">("purchase_record");
  const [note, setNote] = useState("");
  const [expiresAt, setExpiresAt] = useState("");
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");

  const loadAccount = useCallback(async (id: string) => {
    const result = await apiRequest<LessonHours>(
      `/api/v1/students/${encodeURIComponent(id)}/lesson-hours`,
    );
    setData(result);
  }, []);

  useEffect(() => {
    let active = true;
    async function load() {
      try {
        const current = await apiRequest<CurrentUser>("/api/v1/auth/me");
        if (!active) return;
        setUser(current);
        if (current.role === "student") {
          setStudentId(current.id);
          const result = await apiRequest<LessonHours>(
            `/api/v1/students/${encodeURIComponent(current.id)}/lesson-hours`,
          );
          if (active) setData(result);
        }
      } catch (caught) {
        if (!active) return;
        if (caught instanceof Error && caught.message.includes("登录状态")) {
          router.replace("/login");
        } else {
          setError(caught instanceof Error ? caught.message : "课时信息暂时无法加载。");
        }
      } finally {
        if (active) setLoading(false);
      }
    }
    void load();
    return () => { active = false; };
  }, [router]);

  async function handleLookup(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");
    setNotice("");
    setBusy(true);
    try {
      await loadAccount(studentId.trim());
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "查询课时失败。");
    } finally {
      setBusy(false);
    }
  }

  async function handleGrant(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!studentId.trim()) {
      setError("请先输入学员 ID 并查询账户。");
      return;
    }
    const parsedHours = Number(hours);
    if (!Number.isFinite(parsedHours) || parsedHours <= 0 || parsedHours * 60 > 100_000) {
      setError("课时数量必须大于 0，且不超过约 1666 小时。");
      return;
    }
    setError("");
    setNotice("");
    setBusy(true);
    try {
      const csrfToken = await getCsrfToken();
      await apiRequest(
        `/api/v1/admin/students/${encodeURIComponent(studentId.trim())}/lesson-hour-packages`,
        {
          method: "POST",
          headers: { "X-CSRF-Token": csrfToken },
          body: JSON.stringify({
            title: title.trim(),
            units: Math.round(parsedHours * 60),
            source_type: sourceType,
            note,
            expires_at: expiresAt ? new Date(expiresAt).toISOString() : null,
            idempotency_key: crypto.randomUUID(),
          }),
        },
      );
      setNotice("课时包登记成功。");
      await loadAccount(studentId.trim());
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "登记课时包失败。");
    } finally {
      setBusy(false);
    }
  }

  return (
    <main className="dashboardShell">
      <header className="dashboardTopbar">
        <Link className="brand" href="/">Hanbowei<span>OJ</span></Link>
        <Link className="quietButton" href="/dashboard">返回工作台</Link>
      </header>
      <section className="welcomePanel">
        <p className="eyebrow">LESSON HOURS</p>
        <h1>学员课时管理</h1>
        <p>课时余额以分钟记账，页面统一换算为小时展示；所有入账均保留操作流水。</p>
      </section>
      {loading ? <p className="loadingText">正在加载课时信息…</p> : null}
      {error ? <p className="formError dashboardMessage" role="alert">{error}</p> : null}
      {notice ? <p className="formNotice dashboardMessage" role="status">{notice}</p> : null}

      {!loading && user ? (
        <>
          {user.role !== "student" ? (
            <section className="dashboardCard">
              <h2>查询学员课时</h2>
              <form className="compactForm" onSubmit={handleLookup}>
                <label htmlFor="studentId">学员用户 ID</label>
                <input id="studentId" value={studentId} onChange={(event) => setStudentId(event.target.value)} required />
                <button className="secondaryButton" type="submit" disabled={busy}>查询账户</button>
              </form>
            </section>
          ) : null}

          {data ? (
            <section className="dashboardCard">
              <p className="eyebrow">AVAILABLE BALANCE</p>
              <h2>{displayUnits(data.balance_units)} 小时</h2>
              <p className="cardDescription">当前可用课时 · {data.balance_units} 分钟</p>
              <p className="cardDescription">学员 ID：{data.student_id}</p>
            </section>
          ) : null}

          {user.role === "admin" ? (
            <section className="dashboardCard">
              <p className="eyebrow">GRANT LESSON HOURS</p>
              <h2>登记课时包</h2>
              <form className="compactForm" onSubmit={handleGrant}>
                <label htmlFor="packageTitle">课时包名称</label>
                <input id="packageTitle" value={title} onChange={(event) => setTitle(event.target.value)} maxLength={120} required />
                <label htmlFor="packageHours">课时数量（小时）</label>
                <input id="packageHours" type="number" min="0.02" max="1666.66" step="0.01" value={hours} onChange={(event) => setHours(event.target.value)} required />
                <label htmlFor="sourceType">登记类型</label>
                <select id="sourceType" value={sourceType} onChange={(event) => setSourceType(event.target.value as typeof sourceType)}>
                  <option value="purchase_record">购买登记</option>
                  <option value="gift">赠送</option>
                  <option value="adjustment">人工调整</option>
                </select>
                <label htmlFor="packageNote">备注</label>
                <textarea id="packageNote" value={note} onChange={(event) => setNote(event.target.value)} maxLength={500} rows={3} />
                <label htmlFor="expiresAt">到期时间（可选）</label>
                <input id="expiresAt" type="datetime-local" value={expiresAt} onChange={(event) => setExpiresAt(event.target.value)} />
                <button className="secondaryButton" type="submit" disabled={busy || !data}>
                  {busy ? "正在登记…" : "确认登记课时包"}
                </button>
              </form>
              {!data ? <p className="cardDescription">请先查询学员账户，再登记课时包。</p> : null}
            </section>
          ) : null}

          {data ? (
            <>
              <section className="dashboardCard">
                <h2>课时包</h2>
                {data.packages.length ? data.packages.map((item) => (
                  <article className="problemCard" key={item.id}>
                    <h3>{item.title}</h3>
                    <p>{displayUnits(item.total_units)} 小时 · {item.source_type === "gift" ? "赠送" : item.source_type === "adjustment" ? "人工调整" : "购买登记"}</p>
                    <p className="cardDescription">到期：{dateLabel(item.expires_at)}</p>
                  </article>
                )) : <p className="cardDescription">暂无课时包记录。</p>}
              </section>
              <section className="dashboardCard">
                <h2>课时流水</h2>
                {data.ledger.length ? data.ledger.map((item) => (
                  <article className="problemCard" key={item.id}>
                    <h3>{item.reason}</h3>
                    <p>{item.delta_units > 0 ? "+" : ""}{displayUnits(item.delta_units)} 小时 · 余额 {displayUnits(item.balance_after_units)} 小时</p>
                    <p className="cardDescription">{new Intl.DateTimeFormat("zh-CN", { dateStyle: "medium", timeStyle: "short" }).format(new Date(item.created_at))}</p>
                  </article>
                )) : <p className="cardDescription">暂无课时流水。</p>}
              </section>
            </>
          ) : null}
        </>
      ) : null}
    </main>
  );
}

"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useCallback, useEffect, useState } from "react";
import type { FormEvent } from "react";

import { apiRequest, getCsrfToken, type CurrentUser } from "../../lib/api";

type LessonSessionSummary = {
  id: string;
  title: string;
  starts_at: string;
  ends_at: string;
  unit_cost_minutes: number;
  status: string;
  cancellation_reason: string | null;
  cancelled_at: string | null;
  attendance: Array<{ id: string; student_id: string; display_name: string; username: string; status: string; consumed: boolean; reversed: boolean }>;
};

type StudentLessonSession = {
  id: string;
  title: string;
  starts_at: string;
  ends_at: string;
  status: string;
  cancellation_reason: string | null;
  cancelled_at: string | null;
  attendance_status: string;
  unit_cost_minutes: number;
  consumed: boolean;
  reversed: boolean;
};

type LessonHours = {
  student_id: string;
  account_id: string | null;
  balance_units: number;
  available_balance_units: number;
  expired_pending_units: number;
  legacy_reconciliation_required: boolean;
  unit: "minute";
  packages: Array<{
    id: string;
    title: string;
    total_units: number;
    source_type: string;
    expires_at: string | null;
    remaining_units: number;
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
  const [classroomId, setClassroomId] = useState("");
  const [sessions, setSessions] = useState<LessonSessionSummary[]>([]);
  const [studentSessions, setStudentSessions] = useState<StudentLessonSession[]>([]);
  const [sessionTitle, setSessionTitle] = useState("");
  const [startsAt, setStartsAt] = useState("");
  const [durationMinutes, setDurationMinutes] = useState("60");
  const [costMinutes, setCostMinutes] = useState("60");
  const [cancellationReasons, setCancellationReasons] = useState<Record<string, string>>({});
  const [reversalReasons, setReversalReasons] = useState<Record<string, string>>({});
  const [reconciliationReason, setReconciliationReason] = useState("");

  const loadAccount = useCallback(async (id: string) => {
    const result = await apiRequest<LessonHours>(
      `/api/v1/students/${encodeURIComponent(id)}/lesson-hours`,
    );
    setData(result);
  }, []);

  const loadSessions = useCallback(async (id: string) => {
    const result = await apiRequest<LessonSessionSummary[]>(
      `/api/v1/teacher/classrooms/${encodeURIComponent(id)}/lesson-sessions`,
    );
    setSessions(result);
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
          const [result, schedule] = await Promise.all([
            apiRequest<LessonHours>(
              `/api/v1/students/${encodeURIComponent(current.id)}/lesson-hours`,
            ),
            apiRequest<StudentLessonSession[]>(
              `/api/v1/students/${encodeURIComponent(current.id)}/lesson-sessions`,
            ),
          ]);
          if (active) {
            setData(result);
            setStudentSessions(schedule);
          }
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



  async function handleReconcileLegacyBalance(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!data || !studentId.trim()) return;
    const reason = reconciliationReason.trim();
    if (reason.length < 10 || reason.length > 1000) {
      setError("请填写 10 至 1000 个字符的核对依据，说明已查验的学校记录。");
      return;
    }
    setError("");
    setNotice("");
    setBusy(true);
    try {
      const csrfToken = await getCsrfToken();
      await apiRequest(
        `/api/v1/admin/students/${encodeURIComponent(studentId.trim())}/lesson-hour-reconciliation`,
        {
          method: "POST",
          headers: { "X-CSRF-Token": csrfToken },
          body: JSON.stringify({ verified_balance_units: data.balance_units, reason }),
        },
      );
      setNotice("历史课时余额核对已登记，审计记录已保存。");
      setReconciliationReason("");
      await loadAccount(studentId.trim());
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "历史课时余额核对失败。");
    } finally {
      setBusy(false);
    }
  }
  async function handleSettleExpiries() {
    if (!studentId.trim()) return;
    setError("");
    setNotice("");
    setBusy(true);
    try {
      const csrfToken = await getCsrfToken();
      const result = await apiRequest<{ settled_minutes: number; balance_units: number }>(
        `/api/v1/admin/students/${encodeURIComponent(studentId.trim())}/lesson-hour-expiries/settle`,
        { method: "POST", headers: { "X-CSRF-Token": csrfToken } },
      );
      setNotice(result.settled_minutes
        ? `已核销到期课时 ${result.settled_minutes} 分钟。`
        : "没有待核销的到期课时。");
      await loadAccount(studentId.trim());
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "到期课时核销失败。");
    } finally {
      setBusy(false);
    }
  }

  async function handleLoadSessions(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");
    setBusy(true);
    try {
      await loadSessions(classroomId.trim());
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "课次信息暂时无法加载。");
    } finally {
      setBusy(false);
    }
  }

  async function handleCreateSession(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const duration = Number(durationMinutes);
    const cost = Number(costMinutes);
    if (!Number.isInteger(duration) || duration < 1 || duration > 600 ||
        !Number.isInteger(cost) || cost < 1 || cost > 600) {
      setError("课次时长和消课分钟数必须为 1 至 600 的整数。");
      return;
    }
    setError("");
    setNotice("");
    setBusy(true);
    try {
      const csrfToken = await getCsrfToken();
      const start = new Date(startsAt);
      const end = new Date(start.getTime() + duration * 60_000);
      await apiRequest(
        `/api/v1/teacher/classrooms/${encodeURIComponent(classroomId.trim())}/lesson-sessions`,
        {
          method: "POST",
          headers: { "X-CSRF-Token": csrfToken },
          body: JSON.stringify({
            title: sessionTitle.trim(),
            starts_at: start.toISOString(),
            ends_at: end.toISOString(),
            unit_cost_minutes: cost,
          }),
        },
      );
      setNotice("课次已创建，当前班级有效学员已生成待确认出勤记录。");
      setSessionTitle("");
      await loadSessions(classroomId.trim());
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "创建课次失败。");
    } finally {
      setBusy(false);
    }
  }

  async function handleAttendance(sessionId: string, studentIdValue: string, status: "attended" | "excused" | "absent") {
    setError("");
    setNotice("");
    setBusy(true);
    try {
      const csrfToken = await getCsrfToken();
      await apiRequest(
        `/api/v1/teacher/lesson-sessions/${encodeURIComponent(sessionId)}/attendance/${encodeURIComponent(studentIdValue)}`,
        {
          method: "POST",
          headers: { "X-CSRF-Token": csrfToken },
          body: JSON.stringify({ status }),
        },
      );
      setNotice(status === "attended" ? "已确认出勤并按课次规则扣减课时。" : "出勤状态已记录，未扣减课时。");
      await loadSessions(classroomId.trim());
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "更新出勤状态失败。");
    } finally {
      setBusy(false);
    }
  }

  async function handleReverseAttendance(sessionId: string, attendanceId: string, studentIdValue: string) {
    if (!window.confirm("确定冲正这条出勤记录吗？系统会追加反向课时流水，不会删除原始记录。")) {
      return;
    }
    const reason = (reversalReasons[attendanceId] ?? "").trim();
    if (reason.length < 3 || reason.length > 500) {
      setError("请填写 3 至 500 个字符的冲正原因。");
      return;
    }
    setError("");
    setNotice("");
    setBusy(true);
    try {
      const csrfToken = await getCsrfToken();
      await apiRequest(
        `/api/v1/admin/lesson-attendance/${encodeURIComponent(attendanceId)}/reverse`,
        {
          method: "POST",
          headers: { "X-CSRF-Token": csrfToken },
          body: JSON.stringify({ reason }),
        },
      );
      setNotice("课时冲正已登记，原消课流水保留并追加反向流水。");
      await loadSessions(classroomId.trim());
      if (studentId.trim() === studentIdValue) await loadAccount(studentIdValue);
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "课时冲正失败。");
    } finally {
      setBusy(false);
    }
  }

  async function handleCancelSession(sessionId: string) {
    if (!window.confirm("确定取消此课次吗？待确认出勤将标记为取消，已消课记录不会自动退款。")) {
      return;
    }
    const reason = (cancellationReasons[sessionId] ?? "").trim();
    if (reason.length < 3 || reason.length > 500) {
      setError("请填写 3 至 500 个字符的取消原因。");
      return;
    }
    setError("");
    setNotice("");
    setBusy(true);
    try {
      const csrfToken = await getCsrfToken();
      await apiRequest(
        `/api/v1/teacher/lesson-sessions/${encodeURIComponent(sessionId)}/cancel`,
        {
          method: "POST",
          headers: { "X-CSRF-Token": csrfToken },
          body: JSON.stringify({ reason }),
        },
      );
      setNotice("课次已取消，取消原因和操作记录已保存。");
      await loadSessions(classroomId.trim());
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "取消课次失败。");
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


          {user.role === "student" ? (
            <section className="dashboardCard">
              <h2>我的课程安排与出勤</h2>
              {studentSessions.length ? studentSessions.map((session) => (
                <article className="problemCard" key={session.id}>
                  <h3>{session.title}</h3>
                  <p>{new Intl.DateTimeFormat("zh-CN", { dateStyle: "medium", timeStyle: "short" }).format(new Date(session.starts_at))}</p>
                  <p>出勤状态：{session.attendance_status}{session.consumed ? " · 已扣课" : session.reversed ? " · 已冲正" : ""}</p>
                  {session.status === "cancelled" && session.cancellation_reason ? (
                    <p className="cardDescription">取消原因：{session.cancellation_reason}</p>
                  ) : null}
                </article>
              )) : <p className="cardDescription">暂时没有课程安排。</p>}
            </section>
          ) : null}

          {data ? (
            <section className="dashboardCard">
              <p className="eyebrow">AVAILABLE BALANCE</p>
              <h2>{displayUnits(data.available_balance_units)} 小时</h2>
              <p className="cardDescription">当前可用课时 · {data.available_balance_units} 分钟</p>
              {data.expired_pending_units > 0 ? (
                <p className="cardDescription">待核销到期课时 · {displayUnits(data.expired_pending_units)} 小时；该部分不可用于新课次消课。</p>
              ) : null}
              <p className="cardDescription">学员 ID：{data.student_id}</p>
              {data.legacy_reconciliation_required ? (
                <p className="formError" role="alert">
                  历史课时余额尚未人工核对，系统已暂停该账户的出勤扣课。管理员需先依据学校原始课时台账核对余额并登记审计记录。
                </p>
              ) : null}
            </section>
          ) : null}

          {user.role === "admin" && data?.legacy_reconciliation_required ? (
            <section className="dashboardCard">
              <p className="eyebrow">LEGACY BALANCE REVIEW</p>
              <h2>历史课时余额人工核对</h2>
              <p className="cardDescription">
                当前账面余额：{data.balance_units} 分钟。请先查验学校原始课时台账、购买/赠送记录及已上课记录；确认后再登记。系统只检查账面余额与课时包余额是否守恒，不会替代原始凭证核验。
              </p>
              <form className="compactForm" onSubmit={handleReconcileLegacyBalance}>
                <label htmlFor="reconciliationReason">核对依据与说明（10–1000 字符）</label>
                <textarea
                  id="reconciliationReason"
                  value={reconciliationReason}
                  onChange={(event) => setReconciliationReason(event.target.value)}
                  minLength={10}
                  maxLength={1000}
                  rows={4}
                  required
                  placeholder="说明核对了哪些原始记录，以及确认当前余额的依据"
                />
                <button className="secondaryButton" type="submit" disabled={busy || reconciliationReason.trim().length < 10}>
                  {busy ? "正在登记…" : "确认已核对并解除消课限制"}
                </button>
              </form>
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
                <label htmlFor="packageExpiresAt">到期时间（可选，按本地时间填写）</label>
                <input
                  id="packageExpiresAt"
                  type="datetime-local"
                  value={expiresAt}
                  onChange={(event) => setExpiresAt(event.target.value)}
                />
                <button className="secondaryButton" type="submit" disabled={busy || !data}>
                  {busy ? "正在登记…" : "确认登记课时包"}
                </button>
              </form>
              {!data ? <p className="cardDescription">请先查询学员账户，再登记课时包。</p> : null}
            </section>
          ) : null}


          {user.role !== "student" ? (
            <section className="dashboardCard">
              <p className="eyebrow">CLASS SESSIONS</p>
              <h2>排课与出勤</h2>
              <form className="compactForm" onSubmit={handleLoadSessions}>
                <label htmlFor="classroomId">班级 ID</label>
                <input id="classroomId" value={classroomId} onChange={(event) => setClassroomId(event.target.value)} required />
                <button className="quietButton" type="submit" disabled={busy}>加载班级课次</button>
              </form>
              <form className="compactForm" onSubmit={handleCreateSession}>
                <label htmlFor="sessionTitle">课次名称</label>
                <input id="sessionTitle" value={sessionTitle} onChange={(event) => setSessionTitle(event.target.value)} maxLength={200} required />
                <label htmlFor="startsAt">开始时间</label>
                <input id="startsAt" type="datetime-local" value={startsAt} onChange={(event) => setStartsAt(event.target.value)} required />
                <label htmlFor="durationMinutes">课次时长（分钟）</label>
                <input id="durationMinutes" type="number" min="1" max="600" step="1" value={durationMinutes} onChange={(event) => setDurationMinutes(event.target.value)} required />
                <label htmlFor="costMinutes">本次出勤消课（分钟）</label>
                <input id="costMinutes" type="number" min="1" max="600" step="1" value={costMinutes} onChange={(event) => setCostMinutes(event.target.value)} required />
                <button className="secondaryButton" type="submit" disabled={busy || !classroomId.trim()}>创建课次</button>
              </form>
              {sessions.map((session) => (
                <article className="problemCard" key={session.id}>
                  <h3>{session.title}</h3>
                  <p>{new Intl.DateTimeFormat("zh-CN", { dateStyle: "medium", timeStyle: "short" }).format(new Date(session.starts_at))} · 每名出勤学员扣减 {session.unit_cost_minutes} 分钟</p>
                  <p>课次状态：{session.status === "scheduled" ? "已排定" : session.status === "cancelled" ? "已取消" : session.status === "completed" ? "已完成" : session.status}</p>
                  {session.status === "cancelled" && session.cancellation_reason ? (
                    <p className="cardDescription">取消原因：{session.cancellation_reason}</p>
                  ) : null}
                  {session.attendance.map((item) => (
                    <div className="learningActions" key={item.id}>
                      <span>{item.display_name}（{item.username}） · {item.status}{item.consumed ? " · 已消课" : item.reversed ? " · 已冲正" : ""}</span>
                      {user.role === "admin" && item.consumed ? (
                        <div className="compactForm">
                          <label htmlFor={`reversal-reason-${item.id}`}>冲正原因（必填，3–500 字符）</label>
                          <input
                            id={`reversal-reason-${item.id}`}
                            value={reversalReasons[item.id] ?? ""}
                            maxLength={500}
                            onChange={(event) => setReversalReasons((current) => ({
                              ...current,
                              [item.id]: event.target.value,
                            }))}
                            placeholder="例如：误确认出勤，需要退回课时"
                          />
                          <button
                            className="quietButton"
                            type="button"
                            disabled={busy || (reversalReasons[item.id] ?? "").trim().length < 3}
                            onClick={() => void handleReverseAttendance(session.id, item.id, item.student_id)}
                          >
                            {busy ? "处理中…" : "冲正消课"}
                          </button>
                        </div>
                      ) : null}
                      {item.status === "pending" ? (
                        <>
                          <button className="quietButton" type="button" disabled={busy} onClick={() => void handleAttendance(session.id, item.student_id, "attended")}>确认出勤并消课</button>
                          <button className="quietButton" type="button" disabled={busy} onClick={() => void handleAttendance(session.id, item.student_id, "excused")}>请假</button>
                          <button className="quietButton" type="button" disabled={busy} onClick={() => void handleAttendance(session.id, item.student_id, "absent")}>缺勤</button>
                        </>
                      ) : null}
                    </div>
                  ))}
                  {session.status === "scheduled" ? (
                    <div className="compactForm">
                      <label htmlFor={`cancel-reason-${session.id}`}>取消原因（必填，3–500 字符）</label>
                      <input
                        id={`cancel-reason-${session.id}`}
                        value={cancellationReasons[session.id] ?? ""}
                        maxLength={500}
                        onChange={(event) => setCancellationReasons((current) => ({
                          ...current,
                          [session.id]: event.target.value,
                        }))}
                        placeholder="例如：教师临时调整，课程改期"
                      />
                      <button
                        className="quietButton"
                        type="button"
                        disabled={busy || (cancellationReasons[session.id] ?? "").trim().length < 3}
                        onClick={() => void handleCancelSession(session.id)}
                      >
                        {busy ? "处理中…" : "取消课次"}
                      </button>
                    </div>
                  ) : null}
                </article>
              ))}
            </section>
          ) : null}

          {data ? (
            <>
              <section className="dashboardCard">
                <h2>课时包</h2>
                {data.packages.length ? data.packages.map((item) => (
                  <article className="problemCard" key={item.id}>
                    <h3>{item.title}</h3>
                    <p>
                      总计 {displayUnits(item.total_units)} 小时 · 剩余 {displayUnits(item.remaining_units)} 小时 ·{" "}
                      {item.source_type === "gift"
                        ? "赠送"
                        : item.source_type === "adjustment"
                          ? "人工调整"
                          : "购买登记"}
                    </p>
                    <p className="cardDescription">
                      {item.expires_at
                        ? `到期：${new Intl.DateTimeFormat("zh-CN", {
                            dateStyle: "medium",
                            timeStyle: "short",
                          }).format(new Date(item.expires_at))}`
                        : "无到期时间"}
                    </p>
                  </article>
                )) : <p className="cardDescription">暂无课时包记录。</p>}
                {user.role === "admin" ? (
                  <button
                    className="secondaryButton"
                    type="button"
                    disabled={busy || !data.account_id}
                    onClick={() => void handleSettleExpiries()}
                  >
                    {busy ? "处理中…" : "核销已到期课时包"}
                  </button>
                ) : null}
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

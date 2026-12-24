"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import type { FormEvent } from "react";

import { apiRequest, getCsrfToken, type CurrentUser } from "../../lib/api";

type CreatedAccount = {
  id: string;
  username: string;
  display_name: string;
  role: string;
};

function roleLabel(role: CurrentUser["role"]) {
  return { admin: "管理员", teacher: "教师", student: "学生" }[role];
}

export default function DashboardPage() {
  const router = useRouter();
  const [user, setUser] = useState<CurrentUser | null>(null);
  const [loading, setLoading] = useState(true);
  const [notice, setNotice] = useState("");
  const [error, setError] = useState("");
  const [accountName, setAccountName] = useState("");
  const [accountDisplayName, setAccountDisplayName] = useState("");
  const [initialPassword, setInitialPassword] = useState("");
  const [passwordBusy, setPasswordBusy] = useState(false);
  const [currentPassword, setCurrentPassword] = useState("");
  const [newPassword, setNewPassword] = useState("");

  useEffect(() => {
    let active = true;
    apiRequest<CurrentUser>("/api/v1/auth/me")
      .then((current) => {
        if (active) setUser(current);
      })
      .catch(() => {
        if (active) router.replace("/login");
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, [router]);

  async function handleLogout() {
    setError("");
    try {
      const csrfToken = await getCsrfToken();
      await apiRequest<void>("/api/v1/auth/logout", {
        method: "POST",
        headers: { "X-CSRF-Token": csrfToken },
      });
      router.replace("/login");
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "退出失败，请重试。");
    }
  }

  async function handleCreateAccount(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!user) return;
    setError("");
    setNotice("");
    setPasswordBusy(true);
    try {
      const csrfToken = await getCsrfToken();
      const path =
        user.role === "admin" && accountRole === "teacher"
          ? "/api/v1/admin/teachers"
          : "/api/v1/teacher/students";
      const created = await apiRequest<CreatedAccount>(path, {
        method: "POST",
        headers: { "X-CSRF-Token": csrfToken },
        body: JSON.stringify({
          username: accountName,
          display_name: accountDisplayName,
          initial_password: initialPassword,
        }),
      });
      setNotice(`已创建${created.role === "teacher" ? "教师" : "学生"}账号：${created.username} · 用户 ID：${created.id}（添加到班级时需要此 ID）`);
      setAccountName("");
      setAccountDisplayName("");
      setInitialPassword("");
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "创建账号失败。");
    } finally {
      setPasswordBusy(false);
    }
  }

  async function handlePasswordChange(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");
    setNotice("");
    try {
      const csrfToken = await getCsrfToken();
      await apiRequest<{ reauthentication_required: boolean }>("/api/v1/auth/password", {
        method: "POST",
        headers: { "X-CSRF-Token": csrfToken },
        body: JSON.stringify({
          current_password: currentPassword,
          new_password: newPassword,
        }),
      });
      router.replace("/login?passwordChanged=1");
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "密码修改失败。");
    }
  }

  const [accountRole, setAccountRole] = useState<"student" | "teacher">("student");

  if (loading || !user) {
    return <main className="dashboardShell"><p className="loadingText">正在打开学习工作台…</p></main>;
  }

  const canCreateAccounts = user.role === "admin" || user.role === "teacher";

  return (
    <main className="dashboardShell">
      <header className="dashboardTopbar">
        <Link className="brand" href="/">Hanbowei<span>OJ</span></Link>
        <button className="quietButton" type="button" onClick={handleLogout}>退出登录</button>
      </header>

      <section className="welcomePanel">
        <p className="eyebrow">LEARNING WORKSPACE</p>
        <h1>你好，{user.display_name}</h1>
        <p>当前身份：{roleLabel(user.role)} · 账号：{user.username}</p>
      </section>

      {error ? <p className="formError dashboardMessage" role="alert">{error}</p> : null}
      {notice ? <p className="formNotice dashboardMessage" role="status">{notice}</p> : null}

      <section className="dashboardGrid">
        <article className="dashboardCard">
          <p className="eyebrow">YOUR LEARNING</p>
          <h2>沿着 NOI 知识体系循序学习</h2>
          <p className="cardDescription">
            从计算机基础和 C++ 语法开始，逐步进入算法与数据结构。课程按知识点组织，配有讲解、示例代码和练习。
          </p>
          <div className="learningActions">
            <Link className="secondaryButton" href="/lessons">开始课程学习</Link>
            <Link className="quietButton" href="/curriculum">查看知识体系</Link>
            {user.role === "student" ? (
              <Link className="quietButton" href="/learning">我的学习档案</Link>
            ) : null}
            <Link className="quietButton" href="/lesson-hours">学员课时</Link>
          </div>
          <span className="status">课程内容逐步发布</span>
        </article>

        <article className="dashboardCard">
          <p className="eyebrow">PRACTICE & CONTESTS</p>
          <h2>题库训练与在线竞赛</h2>
          <p className="cardDescription">
            在题库中练习 C++17，参加训练赛和模拟赛，并在赛后复盘自己的表现。
          </p>
          <div className="learningActions">
            <Link className="secondaryButton" href="/problems">进入题库</Link>
            <Link className="quietButton" href="/contests">比赛中心</Link>
            {user.role !== "student" ? (
              <Link className="quietButton" href="/teacher/problems">题目管理</Link>
            ) : null}
            {user.role === "student" ? (
              <Link className="quietButton" href="/assignments">我的作业</Link>
            ) : (
              <Link className="quietButton" href="/classrooms">班级与作业</Link>
            )}
          </div>
        </article>

        <article className="dashboardCard">
          <p className="eyebrow">ACCOUNT SECURITY</p>
          <h2>修改登录密码</h2>
          <form className="compactForm" onSubmit={handlePasswordChange}>
            <label htmlFor="currentPassword">当前密码</label>
            <input
              id="currentPassword"
              type="password"
              autoComplete="current-password"
              value={currentPassword}
              onChange={(event) => setCurrentPassword(event.target.value)}
              required
            />
            <label htmlFor="newPassword">新密码（至少 12 个字符）</label>
            <input
              id="newPassword"
              type="password"
              autoComplete="new-password"
              minLength={12}
              maxLength={1024}
              value={newPassword}
              onChange={(event) => setNewPassword(event.target.value)}
              required
            />
            <button className="secondaryButton" type="submit">修改密码并重新登录</button>
          </form>
        </article>

        {canCreateAccounts ? (
          <article className="dashboardCard accountCard">
            <p className="eyebrow">CLASSROOM MANAGEMENT</p>
            <h2>创建账号</h2>
            <form className="compactForm" onSubmit={handleCreateAccount}>
              {user.role === "admin" ? (
                <>
                  <label htmlFor="accountRole">账号类型</label>
                  <select
                    id="accountRole"
                    value={accountRole}
                    onChange={(event) => setAccountRole(event.target.value as "student" | "teacher")}
                  >
                    <option value="student">学生</option>
                    <option value="teacher">教师</option>
                  </select>
                </>
              ) : null}
              <label htmlFor="accountName">登录账号</label>
              <input
                id="accountName"
                value={accountName}
                onChange={(event) => setAccountName(event.target.value)}
                minLength={3}
                maxLength={32}
                pattern="[A-Za-z0-9_-]{3,32}"
                autoComplete="off"
                required
              />
              <label htmlFor="accountDisplayName">学生/教师姓名</label>
              <input
                id="accountDisplayName"
                value={accountDisplayName}
                onChange={(event) => setAccountDisplayName(event.target.value)}
                maxLength={100}
                required
              />
              <label htmlFor="initialPassword">初始密码（至少 12 个字符）</label>
              <input
                id="initialPassword"
                type="password"
                value={initialPassword}
                onChange={(event) => setInitialPassword(event.target.value)}
                minLength={12}
                maxLength={1024}
                autoComplete="new-password"
                required
              />
              <button className="secondaryButton" type="submit" disabled={passwordBusy}>
                {passwordBusy ? "正在创建…" : "创建账号"}
              </button>
            </form>
            <p className="cardDescription">
              请通过安全方式把初始密码交给对应使用者，并提醒首次登录后修改。
            </p>
          </article>
        ) : null}
      </section>

      <footer className="dashboardFooter">HanboweiOJ · 为理解而学习，不止于通过评测。</footer>
    </main>
  );
}

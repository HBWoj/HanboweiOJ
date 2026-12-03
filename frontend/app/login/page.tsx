"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState } from "react";\nimport type { FormEvent } from "react";

import { apiRequest, getCsrfToken, type CurrentUser } from "../../lib/api";

export default function LoginPage() {
  const router = useRouter();
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");
    setBusy(true);
    try {
      const csrfToken = await getCsrfToken();
      await apiRequest<CurrentUser>("/api/v1/auth/login", {
        method: "POST",
        headers: { "X-CSRF-Token": csrfToken },
        body: JSON.stringify({ username, password }),
      });
      router.replace("/dashboard");
      router.refresh();
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "登录失败，请重试。");
    } finally {
      setBusy(false);
    }
  }

  return (
    <main className="authShell">
      <div className="authCard">
        <Link className="brand" href="/">
          Hanbowei<span>OJ</span>
        </Link>
        <p className="eyebrow">WELCOME BACK</p>
        <h1>登录学习平台</h1>
        <p className="authIntro">使用老师分配给你的账号进入学习工作台。</p>

        <form className="authForm" onSubmit={handleSubmit}>
          <label htmlFor="username">账号</label>
          <input
            id="username"
            autoComplete="username"
            autoCapitalize="none"
            spellCheck={false}
            minLength={3}
            maxLength={32}
            value={username}
            onChange={(event) => setUsername(event.target.value)}
            required
          />

          <label htmlFor="password">密码</label>
          <input
            id="password"
            type="password"
            autoComplete="current-password"
            maxLength={1024}
            value={password}
            onChange={(event) => setPassword(event.target.value)}
            required
          />

          {error ? <p className="formError" role="alert">{error}</p> : null}
          <button className="primaryButton" type="submit" disabled={busy}>
            {busy ? "正在登录…" : "登录"}
          </button>
        </form>

        <p className="authFootnote">账号由老师或管理员创建。如无法登录，请联系老师。</p>
        <Link className="backLink" href="/">返回首页</Link>
      </div>
    </main>
  );
}

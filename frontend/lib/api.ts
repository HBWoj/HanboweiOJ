const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";

export type CurrentUser = {
  id: string;
  username: string;
  display_name: string;
  role: "admin" | "teacher" | "student";
};

type CsrfResponse = {
  csrf_token: string;
};

export async function getCsrfToken(): Promise<string> {
  const response = await fetch(`${API_BASE_URL}/api/v1/auth/csrf`, {
    credentials: "include",
    cache: "no-store",
  });
  if (!response.ok) {
    throw new Error("暂时无法建立安全连接，请稍后重试。");
  }
  const data = (await response.json()) as CsrfResponse;
  return data.csrf_token;
}

export async function apiRequest<T>(
  path: string,
  options: RequestInit = {},
): Promise<T> {
  const headers = new Headers(options.headers);
  if (!headers.has("Content-Type")) {
    headers.set("Content-Type", "application/json");
  }

  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...options,
    credentials: "include",
    cache: "no-store",
    headers,
  });

  if (!response.ok) {
    if (response.status === 401) {
      throw new Error("账号或密码不正确，或登录状态已失效。");
    }
    if (response.status === 403) {
      throw new Error("安全验证未通过，请刷新页面后重试。");
    }
    if (response.status === 429) {
      throw new Error("尝试次数较多，请稍后再试。");
    }
    if (response.status >= 500) {
      throw new Error("服务暂时不可用，请稍后重试。");
    }
    const data = (await response.json().catch(() => ({}))) as {
      detail?: string;
    };
    throw new Error(data.detail ?? "请求未能完成。");
  }

  if (response.status === 204) {
    return undefined as T;
  }
  return (await response.json()) as T;
}

export { API_BASE_URL };

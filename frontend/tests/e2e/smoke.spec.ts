import { expect, test } from "@playwright/test";

test("homepage explains the learning modules and current judging status", async ({ page }) => {
  await page.goto("/");

  await expect(page.getByRole("heading", { name: "学习工作台" })).toBeVisible();
  await expect(page.getByRole("heading", { name: "知识体系" })).toBeVisible();
  await expect(page.getByText("真实代码评测尚未开放")).toBeVisible();
  await expect(page.getByRole("link", { name: "登录平台" })).toHaveAttribute("href", "/login");
});

test("login page exposes accessible account and password fields", async ({ page }) => {
  await page.goto("/login");

  await expect(page.getByRole("heading", { name: "登录学习平台" })).toBeVisible();
  await expect(page.getByLabel("账号")).toBeVisible();
  await expect(page.getByLabel("密码")).toBeVisible();
  await expect(page.getByRole("button", { name: "登录" })).toBeVisible();
});

"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useCallback, useEffect, useState } from "react";
import type { FormEvent } from "react";

import { apiRequest, getCsrfToken, type CurrentUser } from "../../lib/api";

type Classroom = {
  id: string;
  name: string;
  teacher_id: string;
  status: string;
  student_count: number;
};
type AssignableProblemVersion = { id: string; slug: string; title: string; version: number };
type Assignment = {
  id: string;
  classroom_id: string;
  title: string;
  problem_version_id: string;
  status: string;
  available_at: string | null;
  due_at: string | null;
};

export default function ClassroomsPage() {
  const router = useRouter();
  const [user, setUser] = useState<CurrentUser | null>(null);
  const [classrooms, setClassrooms] = useState<Classroom[]>([]);
  const [assignments, setAssignments] = useState<Assignment[]>([]);
  const [assignableVersions, setAssignableVersions] = useState<AssignableProblemVersion[]>([]);
  const [className, setClassName] = useState("");
  const [adminTeacherId, setAdminTeacherId] = useState("");
  const [studentIds, setStudentIds] = useState<Record<string, string>>({});
  const [assignmentFields, setAssignmentFields] = useState<Record<string, {
    versionId: string;
    title: string;
    instructions: string;
    availableAt: string;
    dueAt: string;
  }>>({});
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState("");
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");

  const loadData = useCallback(async () => {
    const [current, classItems, assignmentItems, versionItems] = await Promise.all([
      apiRequest<CurrentUser>("/api/v1/auth/me"),
      apiRequest<Classroom[]>("/api/v1/classrooms"),
      apiRequest<Assignment[]>("/api/v1/assignments"),
      apiRequest<AssignableProblemVersion[]>("/api/v1/assignable-problem-versions"),
    ]);
    setUser(current);
    setClassrooms(classItems);
    setAssignments(assignmentItems);
    setAssignableVersions(versionItems);
  }, []);

  useEffect(() => {
    let active = true;
    async function load() {
      try {
        const [current, classItems, assignmentItems, versionItems] = await Promise.all([
          apiRequest<CurrentUser>("/api/v1/auth/me"),
          apiRequest<Classroom[]>("/api/v1/classrooms"),
          apiRequest<Assignment[]>("/api/v1/assignments"),
          apiRequest<AssignableProblemVersion[]>("/api/v1/assignable-problem-versions"),
        ]);
        if (active) {
          setUser(current);
          setClassrooms(classItems);
          setAssignments(assignmentItems);
          setAssignableVersions(versionItems);
        }
      } catch (caught) {
        if (!active) return;
        if (caught instanceof Error && caught.message.includes("登录状态")) {
          router.replace("/login");
        } else {
          setError(caught instanceof Error ? caught.message : "班级信息暂时无法加载。");
        }
      } finally {
        if (active) setLoading(false);
      }
    }
    void load();
    return () => {
      active = false;
    };
  }, [router]);

  async function createClass(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");
    setNotice("");
    setBusy("class");
    try {
      const csrfToken = await getCsrfToken();
      await apiRequest<Classroom>("/api/v1/teacher/classrooms", {
        method: "POST",
        headers: { "X-CSRF-Token": csrfToken },
        body: JSON.stringify({
          name: className,
          ...(user?.role === "admin" ? { teacher_id: adminTeacherId } : {}),
        }),
      });
      setClassName("");
      setAdminTeacherId("");
      setNotice("班级创建成功。");
      await loadData();
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "创建班级失败。");
    } finally {
      setBusy("");
    }
  }

  async function addStudent(event: FormEvent<HTMLFormElement>, classroomId: string) {
    event.preventDefault();
    setError("");
    setNotice("");
    setBusy(`student-${classroomId}`);
    try {
      const csrfToken = await getCsrfToken();
      await apiRequest<{ status: string }>(`/api/v1/teacher/classrooms/${classroomId}/students`, {
        method: "POST",
        headers: { "X-CSRF-Token": csrfToken },
        body: JSON.stringify({ student_id: studentIds[classroomId] }),
      });
      setStudentIds((current) => ({ ...current, [classroomId]: "" }));
      setNotice("学生已加入班级。");
      await loadData();
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "添加学生失败。");
    } finally {
      setBusy("");
    }
  }

  async function createAssignment(event: FormEvent<HTMLFormElement>, classroomId: string) {
    event.preventDefault();
    setError("");
    setNotice("");
    setBusy(`assignment-${classroomId}`);
    const fields = assignmentFields[classroomId] ?? {
      versionId: "",
      title: "",
      instructions: "",
      availableAt: "",
      dueAt: "",
    };
    try {
      const csrfToken = await getCsrfToken();
      await apiRequest<Assignment>(`/api/v1/teacher/classrooms/${classroomId}/assignments`, {
        method: "POST",
        headers: { "X-CSRF-Token": csrfToken },
        body: JSON.stringify({
          problem_version_id: fields.versionId,
          title: fields.title,
          instructions: fields.instructions,
          available_at: fields.availableAt ? new Date(fields.availableAt).toISOString() : null,
          due_at: fields.dueAt ? new Date(fields.dueAt).toISOString() : null,
        }),
      });
      setAssignmentFields((current) => ({
        ...current,
        [classroomId]: {
          versionId: "",
          title: "",
          instructions: "",
          availableAt: "",
          dueAt: "",
        },
      }));
      setNotice("作业已发布。");
      await loadData();
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "发布作业失败。");
    } finally {
      setBusy("");
    }
  }

  function updateAssignmentField(
    classroomId: string,
    field: "versionId" | "title" | "instructions" | "availableAt" | "dueAt",
    value: string,
  ) {
    setAssignmentFields((current) => {
      const existing = current[classroomId] ?? {
        versionId: "",
        title: "",
        instructions: "",
        availableAt: "",
        dueAt: "",
      };
      return {
        ...current,
        [classroomId]: { ...existing, [field]: value },
      };
    });
  }

  return (
    <main className="dashboardShell">
      <header className="dashboardTopbar">
        <Link className="brand" href="/">Hanbowei<span>OJ</span></Link>
        <Link className="quietButton" href="/dashboard">返回工作台</Link>
      </header>
      <section className="welcomePanel">
        <p className="eyebrow">TEACHER WORKSPACE</p>
        <h1>班级与作业管理</h1>
        <p>创建班级、添加学生，并将已发布题目安排为课堂作业。</p>
      </section>
      {loading ? <p className="loadingText">正在加载班级…</p> : null}
      {error ? <p className="formError dashboardMessage" role="alert">{error}</p> : null}
      {notice ? <p className="formNotice dashboardMessage" role="status">{notice}</p> : null}

      {!loading && user ? (
        <>
          {user.role !== "student" ? <section className="dashboardCard classCreateCard">
            <p className="eyebrow">CREATE CLASSROOM</p>
            <h2>创建班级</h2>
            <form className="compactForm" onSubmit={createClass}>
              <label htmlFor="className">班级名称</label>
              <input id="className" value={className} onChange={(event) => setClassName(event.target.value)} maxLength={120} required />
              {user.role === "admin" ? (
                <>
                  <label htmlFor="adminTeacherId">负责教师用户 ID</label>
                  <input id="adminTeacherId" value={adminTeacherId} onChange={(event) => setAdminTeacherId(event.target.value)} required />
                </>
              ) : null}
              <button className="secondaryButton" type="submit" disabled={busy === "class"}>
                {busy === "class" ? "正在创建…" : "创建班级"}
              </button>
            </form>
          </section> : null}

          <section className="classroomList">
            <h2>我的班级</h2>
            {classrooms.length ? classrooms.map((classroom) => {
              const fields = assignmentFields[classroom.id] ?? {
                versionId: "",
                title: "",
                instructions: "",
                availableAt: "",
                dueAt: "",
              };
              const classAssignments = assignments.filter((item) => item.classroom_id === classroom.id);
              return (
                <article className="dashboardCard classroomCard" key={classroom.id}>
                  <div className="classroomHeading">
                    <div>
                      <h3>{classroom.name}</h3>
                      <p>{classroom.student_count} 名在班学生 · {classroom.status === "active" ? "正常" : "已归档"}</p>
                    </div>
                    <span className="status">{classroom.id.slice(0, 8)}</span>
                    {user.role !== "student" ? (
                      <Link
                        className="quietButton"
                        href={`/classrooms/${encodeURIComponent(classroom.id)}/learning`}
                      >
                        学习分析
                      </Link>
                    ) : null}
                  </div>

                  {user.role !== "student" ? (
                    <>
                      <form className="inlineActionForm" onSubmit={(event) => void addStudent(event, classroom.id)}>
                        <label htmlFor={`student-${classroom.id}`}>添加学生（用户 ID）</label>
                        <div className="inlineActionRow">
                          <input
                            id={`student-${classroom.id}`}
                            value={studentIds[classroom.id] ?? ""}
                            onChange={(event) => setStudentIds((current) => ({ ...current, [classroom.id]: event.target.value }))}
                            placeholder="粘贴学生用户 ID"
                            required
                          />
                          <button className="quietButton" type="submit" disabled={busy === `student-${classroom.id}`}>添加</button>
                        </div>
                      </form>

                      <form className="compactForm assignmentForm" onSubmit={(event) => void createAssignment(event, classroom.id)}>
                    <h4>发布作业</h4>
                    <label htmlFor={`version-${classroom.id}`}>选择已发布题目</label>
                    <select id={`version-${classroom.id}`} value={fields.versionId} onChange={(event) => updateAssignmentField(classroom.id, "versionId", event.target.value)} required>
                      <option value="">请选择题目版本</option>
                      {assignableVersions.map((version) => (
                        <option key={version.id} value={version.id}>
                          {version.title}（{version.slug} · v{version.version}）
                        </option>
                      ))}
                    </select>
                    {!assignableVersions.length ? <p className="cardDescription">当前没有可用于作业的已发布题目版本。题目需通过发布审核后才会出现在这里。</p> : null}
                    <label htmlFor={`title-${classroom.id}`}>作业名称</label>
                    <input id={`title-${classroom.id}`} value={fields.title} onChange={(event) => updateAssignmentField(classroom.id, "title", event.target.value)} maxLength={200} required />
                    <label htmlFor={`instructions-${classroom.id}`}>作业说明</label>
                    <textarea id={`instructions-${classroom.id}`} value={fields.instructions} onChange={(event) => updateAssignmentField(classroom.id, "instructions", event.target.value)} rows={2} />
                    <div className="dateFields">
                      <div>
                        <label htmlFor={`available-${classroom.id}`}>开放时间</label>
                        <input id={`available-${classroom.id}`} type="datetime-local" value={fields.availableAt} onChange={(event) => updateAssignmentField(classroom.id, "availableAt", event.target.value)} />
                      </div>
                      <div>
                        <label htmlFor={`due-${classroom.id}`}>截止时间</label>
                        <input id={`due-${classroom.id}`} type="datetime-local" value={fields.dueAt} onChange={(event) => updateAssignmentField(classroom.id, "dueAt", event.target.value)} />
                      </div>
                    </div>
                    <button className="secondaryButton" type="submit" disabled={busy === `assignment-${classroom.id}` || !assignableVersions.length}>
                      {busy === `assignment-${classroom.id}` ? "正在发布…" : "发布作业"}
                    </button>
                      </form>
                    </>
                  ) : null}

                  <div className="classAssignmentList">
                    <h4>已发布作业</h4>
                    {classAssignments.length ? classAssignments.map((assignment) => (
                      <div className="assignmentRow" key={assignment.id}>
                        <span>{assignment.title}</span>
                        <small>题目版本 {assignment.problem_version_id.slice(0, 8)}</small>
                        <Link
                          className="quietButton"
                          href={`/classrooms/${encodeURIComponent(classroom.id)}/assignments/${encodeURIComponent(assignment.id)}`}
                        >
                          查看进度
                        </Link>
                      </div>
                    )) : <p className="cardDescription">还没有发布作业。</p>}
                  </div>
                </article>
              );
            }) : <p className="emptyState">还没有班级，先创建一个班级。</p>}
          </section>
        </>
      ) : null}
      <footer className="dashboardFooter">教学管理以班级为单位，关注每位学生的真实学习进度。</footer>
    </main>
  );
}

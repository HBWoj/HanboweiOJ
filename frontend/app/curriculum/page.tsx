"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";

import { apiRequest, type CurrentUser } from "../../lib/api";

type Stage = {
  id: "beginner" | "intermediate" | "noi";
  title: string;
  order: number;
  difficulty_range: number[];
  knowledge_point_count: number;
  description: string;
};

type KnowledgePoint = {
  id: string;
  title: string;
  domain: string;
  difficulty: number;
  source_page: number;
  summary: string;
  status: string;
};

type StageResponse = {
  syllabus_version: string;
  stages: Stage[];
};

type PointResponse = {
  items: KnowledgePoint[];
};

const stageLabels = {
  beginner: "入门级",
  intermediate: "提高级",
  noi: "NOI级",
};

export default function CurriculumPage() {
  const router = useRouter();
  const [stages, setStages] = useState<Stage[]>([]);
  const [points, setPoints] = useState<KnowledgePoint[]>([]);
  const [selectedStage, setSelectedStage] = useState<Stage["id"]>("beginner");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;
    async function loadCurriculum() {
      try {
        const stageData = await apiRequest<StageResponse>("/api/v1/curriculum/stages");
        const pointGroups = await Promise.all(
          stageData.stages.map((stage) =>
            apiRequest<PointResponse>(
              `/api/v1/curriculum/knowledge-points?stage=${stage.id}`,
            ),
          ),
        );
        if (active) {
          setStages(stageData.stages);
          setPoints(pointGroups.flatMap((group) => group.items));
        }
      } catch (caught) {
        if (active) {
          if (caught instanceof Error && caught.message.includes("登录状态")) {
            router.replace("/login");
          } else {
            setError(caught instanceof Error ? caught.message : "课程目录暂时无法加载。");
          }
        }
      } finally {
        if (active) setLoading(false);
      }
    }
    void loadCurriculum();
    return () => {
      active = false;
    };
  }, [router]);

  const visiblePoints = points.filter((point) => point.id.startsWith(`${selectedStage}.`));
  const domains = Array.from(new Set(visiblePoints.map((point) => point.domain)));

  return (
    <main className="dashboardShell">
      <header className="dashboardTopbar">
        <Link className="brand" href="/">Hanbowei<span>OJ</span></Link>
        <Link className="quietButton" href="/dashboard">返回工作台</Link>
      </header>

      <section className="welcomePanel">
        <p className="eyebrow">NOI 2025 CURRICULUM</p>
        <h1>知识体系</h1>
        <p>按入门级、提高级、NOI级逐层学习。高级阶段包含低级阶段的知识范围。</p>
      </section>

      {error ? <p className="formError dashboardMessage" role="alert">{error}</p> : null}
      {loading ? <p className="loadingText">正在加载知识目录…</p> : null}

      {!loading && !error ? (
        <>
          <nav className="stageTabs" aria-label="选择学习阶段">
            {stages.map((stage) => (
              <button
                className={selectedStage === stage.id ? "stageTab active" : "stageTab"}
                key={stage.id}
                type="button"
                onClick={() => setSelectedStage(stage.id)}
              >
                <span>{stage.title}</span>
                <small>{stage.knowledge_point_count} 个知识点</small>
              </button>
            ))}
          </nav>

          <section className="curriculumIntro">
            <div>
              <p className="eyebrow">{stageLabels[selectedStage]}</p>
              <h2>循序渐进，逐步掌握</h2>
              <p>
                难度系数范围：
                {stages.find((stage) => stage.id === selectedStage)?.difficulty_range.join("–")}
                。知识点映射以 2025 年修订版 NOI 大纲为依据，课程讲解将由教师逐项审核后发布。
              </p>
            </div>
            <span className="status">目录版 · 教学内容建设中</span>
          </section>

          <section className="curriculumGroups">
            {domains.map((domain) => (
              <article className="curriculumDomain" key={domain}>
                <h3>{domain}</h3>
                <div className="knowledgeGrid">
                  {visiblePoints
                    .filter((point) => point.domain === domain)
                    .map((point) => (
                      <div className="knowledgeCard" key={point.id}>
                        <div className="knowledgeMeta">
                          <span>难度 {point.difficulty}</span>
                          <span>大纲页码 {point.source_page}</span>
                        </div>
                        <h4>{point.title}</h4>
                        <p>{point.summary}</p>
                        <span className="reviewLabel">教学内容待建设</span>
                      </div>
                    ))}
                </div>
              </article>
            ))}
          </section>
        </>
      ) : null}

      <footer className="dashboardFooter">
        HanboweiOJ · 按照知识体系学习，扎实掌握每一步。
      </footer>
    </main>
  );
}

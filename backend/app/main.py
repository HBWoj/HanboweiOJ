import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.account_routes import router as account_router
from app.auth_routes import router as auth_router
from app.classroom_routes import router as classroom_router
from app.contest_routes import router as contest_router
from app.curriculum_routes import router as curriculum_router
from app.learning_routes import router as learning_router
from app.lesson_hour_routes import router as lesson_hour_router
from app.lesson_routes import router as lesson_router
from app.problem_routes import router as problem_router
from app.request_limits import (
    MAX_REQUEST_BODY_BYTES,
    MAX_TEST_PACKAGE_UPLOAD_BYTES,
    RequestBodyLimitMiddleware,
)
from app.submission_routes import router as submission_router

# 从环境变量读取允许跨域访问的前端地址。
# 如果没有设置环境变量，则使用三套本地开发环境的默认地址。
_default_cors_origins = "http://localhost:3000,http://localhost:3001,http://localhost:3002"

cors_origins = [
    origin.strip()
    for origin in os.getenv("CORS_ORIGINS", _default_cors_origins).split(",")
    if origin.strip()
]

# 不允许空来源配置，也不允许使用通配符。
if not cors_origins or "*" in cors_origins:
    raise ValueError("CORS_ORIGINS must contain explicit allowed origins")


app = FastAPI(
    title="HanboweiOJ API",
    version="0.1.0",
    description="面向青少年信息学奥赛学习的教学型 OJ API",
)

app.add_middleware(
    RequestBodyLimitMiddleware,
    max_body_bytes=MAX_REQUEST_BODY_BYTES,
    path_limits={
        ("PUT", "/api/v1/problems/*/versions/*/test-package"): MAX_TEST_PACKAGE_UPLOAD_BYTES
    },
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
    allow_headers=["Authorization", "Content-Type", "X-CSRF-Token", "X-Content-SHA256"],
)

app.include_router(auth_router)
app.include_router(classroom_router)
app.include_router(contest_router)
app.include_router(curriculum_router)
app.include_router(lesson_router)
app.include_router(learning_router)
app.include_router(lesson_hour_router)
app.include_router(problem_router)
app.include_router(submission_router)
app.include_router(account_router)


@app.get("/health", tags=["health"])
async def health_check() -> dict[str, str]:
    return {"status": "ok", "service": "hanbowei-oj-api"}


@app.get("/api/v1", tags=["meta"])
async def api_root() -> dict[str, str]:
    return {"name": "HanboweiOJ API", "version": "0.1.0"}

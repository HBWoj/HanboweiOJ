from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.authorization import get_authenticated_user
from app.db import Base, get_db
from app.domain_models import Problem, ProblemVersion, TestPackage
from app.main import app
from app.models import User


def create_actor(db: Session, username: str, role: str) -> User:
    actor = User(
        username=username,
        display_name=username,
        password_hash="test-hash",
        role=role,
    )
    db.add(actor)
    db.commit()
    return actor


def setup_client(actor_role: str, username: str):
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    db = Session(engine)
    actor = create_actor(db, username, actor_role)
    app.dependency_overrides[get_db] = lambda: db
    app.dependency_overrides[get_authenticated_user] = lambda: actor
    return engine, db, actor, TestClient(app)


def cleanup(engine, db):
    app.dependency_overrides.clear()
    db.close()
    engine.dispose()


def payload(slug="two-sum"):
    return {
        "slug": slug,
        "title": "两数之和",
        "statement_md": "输入两个整数，输出它们的和。",
        "input_format": "一行两个整数。",
        "output_format": "输出一个整数。",
        "constraints_text": "两个整数的绝对值不超过1000。",
        "samples": [{"input": "1 2", "output": "3"}],
        "time_limit_ms": 1000,
        "memory_limit_mb": 128,
        "knowledge_point_ids": ["beginner.cpp.constants_variables"],
        "tags": ["入门", "输入输出"],
        "difficulty": "入门",
    }


def test_teacher_can_create_a_draft_problem(monkeypatch):
    monkeypatch.setattr("app.problem_routes._require_origin_and_csrf", lambda request: None)
    engine, db, teacher, client = setup_client("teacher", "problemteacher")
    try:
        response = client.post("/api/v1/problems", json=payload())
        assert response.status_code == 201
        assert response.json()["slug"] == "two-sum"
        assert response.json()["status"] == "draft"
        saved = db.scalar(select(Problem).where(Problem.slug == "two-sum"))
        assert saved is not None
        version = db.scalar(select(ProblemVersion).where(ProblemVersion.problem_id == saved.id))
        assert version is not None
        assert version.status == "draft"
        assert saved.owner_id == teacher.id
    finally:
        cleanup(engine, db)


def test_problem_rejects_unknown_or_duplicate_knowledge_point_ids(monkeypatch):
    monkeypatch.setattr("app.problem_routes._require_origin_and_csrf", lambda request: None)
    engine, db, _teacher, client = setup_client("teacher", "invalidknowledgepointteacher")
    try:
        unknown = payload("unknown-point-problem")
        unknown["knowledge_point_ids"] = ["beginner.not-a-real-point"]
        response = client.post("/api/v1/problems", json=unknown)
        assert response.status_code == 422

        duplicate = payload("duplicate-point-problem")
        duplicate["knowledge_point_ids"] = [
            "beginner.cpp.constants_variables",
            "beginner.cpp.constants_variables",
        ]
        response = client.post("/api/v1/problems", json=duplicate)
        assert response.status_code == 422
        assert db.query(Problem).count() == 0
    finally:
        cleanup(engine, db)


def test_problem_revision_rejects_unknown_knowledge_point_ids(monkeypatch):
    monkeypatch.setattr("app.problem_routes._require_origin_and_csrf", lambda request: None)
    engine, db, _teacher, client = setup_client("teacher", "revisionknowledgepointteacher")
    try:
        created = client.post("/api/v1/problems", json=payload("knowledge-revision-problem"))
        assert created.status_code == 201
        response = client.post(
            "/api/v1/problems/knowledge-revision-problem/versions",
            json={
                "statement_md": "新版本",
                "input_format": "输入",
                "output_format": "输出",
                "constraints_text": "范围",
                "samples": [{"input": "1", "output": "1"}],
                "knowledge_point_ids": ["beginner.not-a-real-point"],
            },
        )
        assert response.status_code == 422
        assert db.query(ProblemVersion).count() == 1
    finally:
        cleanup(engine, db)


def test_student_cannot_create_or_read_unpublished_problem(monkeypatch):
    monkeypatch.setattr("app.problem_routes._require_origin_and_csrf", lambda request: None)
    engine, db, student, client = setup_client("student", "problemstudent")
    try:
        response = client.post("/api/v1/problems", json=payload())
        assert response.status_code == 403

        problem = Problem(slug="private-draft", title="私有草稿", owner_id=student.id)
        db.add(problem)
        db.flush()
        db.add(
            ProblemVersion(
                problem_id=problem.id,
                version=1,
                statement_md="Draft statement",
                input_format="Input",
                output_format="Output",
                constraints_text="Constraints",
            )
        )
        db.commit()

        assert client.get("/api/v1/problems/private-draft").status_code == 404
        assert client.get("/api/v1/problems").json() == []
    finally:
        cleanup(engine, db)


def test_students_only_receive_published_problem_versions():
    engine, db, teacher, client = setup_client("teacher", "publishedteacher")
    try:
        problem = Problem(
            slug="published-one", title="已发布题目", owner_id=teacher.id, status="published"
        )
        db.add(problem)
        db.flush()
        db.add(
            ProblemVersion(
                problem_id=problem.id,
                version=1,
                statement_md="Published statement",
                input_format="Input",
                output_format="Output",
                constraints_text="Constraints",
                samples=[{"input": "2 3", "output": "5"}],
                status="published",
            )
        )
        db.commit()

        # Switch the authenticated actor to a student after seeding the published data.
        student = create_actor(db, "publishedstudent", "student")
        app.dependency_overrides[get_authenticated_user] = lambda: student

        listing = client.get("/api/v1/problems")
        assert listing.status_code == 200
        assert [item["slug"] for item in listing.json()] == ["published-one"]

        detail = client.get("/api/v1/problems/published-one")
        assert detail.status_code == 200
        assert detail.json()["samples"][0]["output"] == "5"
    finally:
        cleanup(engine, db)


def test_duplicate_problem_slug_returns_conflict(monkeypatch):
    monkeypatch.setattr("app.problem_routes._require_origin_and_csrf", lambda request: None)
    engine, db, _teacher, client = setup_client("teacher", "duplicateproblemteacher")
    try:
        first = client.post("/api/v1/problems", json=payload())
        second = client.post("/api/v1/problems", json=payload())
        assert first.status_code == 201
        assert second.status_code == 409
    finally:
        cleanup(engine, db)


def test_new_draft_revision_does_not_replace_published_student_version(monkeypatch):
    monkeypatch.setattr("app.problem_routes._require_origin_and_csrf", lambda request: None)
    engine, db, teacher, client = setup_client("teacher", "revisionteacher")
    try:
        problem = Problem(
            slug="revision-problem",
            title="版本化题目",
            owner_id=teacher.id,
            status="published",
        )
        db.add(problem)
        db.flush()
        original = ProblemVersion(
            problem_id=problem.id,
            version=1,
            statement_md="已发布版本",
            input_format="输入",
            output_format="输出",
            constraints_text="范围",
            samples=[{"input": "1", "output": "1"}],
            status="published",
        )
        db.add(original)
        db.commit()

        new_revision = client.post(
            "/api/v1/problems/revision-problem/versions",
            json={
                "statement_md": "待审核的新版本",
                "input_format": "新输入",
                "output_format": "新输出",
                "constraints_text": "新范围",
                "samples": [{"input": "2", "output": "2"}],
            },
        )
        assert new_revision.status_code == 201
        assert new_revision.json()["latest_version"] == 2

        teacher_view = client.get("/api/v1/problems/revision-problem")
        assert teacher_view.status_code == 200
        assert teacher_view.json()["latest_version"] == 2
        assert teacher_view.json()["statement_md"] == "待审核的新版本"

        student = create_actor(db, "revisionstudent", "student")
        app.dependency_overrides[get_authenticated_user] = lambda: student
        student_view = client.get("/api/v1/problems/revision-problem")
        assert student_view.status_code == 200
        assert student_view.json()["latest_version"] == 1
        assert student_view.json()["statement_md"] == "已发布版本"
    finally:
        cleanup(engine, db)


def test_teacher_cannot_create_revision_for_another_teachers_problem(monkeypatch):
    monkeypatch.setattr("app.problem_routes._require_origin_and_csrf", lambda request: None)
    engine, db, _teacher, client = setup_client("teacher", "outsiderevisionteacher")
    try:
        owner = create_actor(db, "problemowner", "teacher")
        problem = Problem(
            slug="owned-by-someone-else",
            title="他人题目",
            owner_id=owner.id,
            status="published",
        )
        db.add(problem)
        db.flush()
        db.add(
            ProblemVersion(
                problem_id=problem.id,
                version=1,
                statement_md="已发布",
                input_format="输入",
                output_format="输出",
                constraints_text="范围",
                status="published",
            )
        )
        db.commit()

        response = client.post(
            "/api/v1/problems/owned-by-someone-else/versions",
            json={
                "statement_md": "不允许",
                "input_format": "输入",
                "output_format": "输出",
                "constraints_text": "范围",
                "samples": [{"input": "1", "output": "1"}],
            },
        )
        assert response.status_code == 404
    finally:
        cleanup(engine, db)


def _test_package_archive(version_id):
    import io
    import json
    import zipfile

    manifest = {
        "schema_version": 1,
        "problem_version_id": str(version_id),
        "tests": [{"index": 1, "input": "tests/1.in", "answer": "tests/1.out", "score": 100}],
    }
    output = io.BytesIO()
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("manifest.json", json.dumps(manifest).encode())
        archive.writestr("tests/1.in", b"1 2\\n")
        archive.writestr("tests/1.out", b"3\\n")
    return output.getvalue()


def test_test_package_upload_requires_owner_and_independent_review(tmp_path, monkeypatch):
    import hashlib

    from app.domain_models import TestPackage, TestPackageReview

    monkeypatch.setattr("app.problem_routes._require_origin_and_csrf", lambda request: None)
    monkeypatch.setenv("TEST_PACKAGE_STORAGE_ROOT", str(tmp_path / "private-tests"))
    engine, db, owner, client = setup_client("teacher", "packageowner")
    try:
        created = client.post("/api/v1/problems", json=payload("package-review-problem"))
        assert created.status_code == 201
        problem = db.scalar(select(Problem).where(Problem.slug == "package-review-problem"))
        version = db.scalar(select(ProblemVersion).where(ProblemVersion.problem_id == problem.id))
        archive = _test_package_archive(version.id)
        checksum = hashlib.sha256(archive).hexdigest()
        url = f"/api/v1/problems/{problem.slug}/versions/{version.id}/test-package"
        uploaded = client.put(
            url,
            content=archive,
            headers={
                "Content-Type": "application/zip",
                "X-Content-SHA256": checksum,
            },
        )
        assert uploaded.status_code == 201
        assert uploaded.json()["status"] == "verified"
        assert uploaded.json()["review_status"] == "pending"
        package = db.scalar(select(TestPackage).where(TestPackage.problem_version_id == version.id))
        assert package is not None
        assert package.storage_key.startswith("sha256/")

        own_review = client.post(
            f"{url}/reviews",
            json={"decision": "approved", "notes": "作者不能审核自己的数据"},
        )
        assert own_review.status_code == 403

        reviewer = create_actor(db, "independentreviewer", "teacher")
        app.dependency_overrides[get_authenticated_user] = lambda: reviewer
        reviewed = client.post(
            f"{url}/reviews",
            json={"decision": "approved", "notes": "已独立检查边界数据"},
        )
        assert reviewed.status_code == 201
        assert reviewed.json()["decision"] == "approved"
        db.refresh(package)
        assert package.review_status == "approved"
        review = db.scalar(
            select(TestPackageReview).where(TestPackageReview.test_package_id == package.id)
        )
        assert review is not None
        assert review.reviewer_id == reviewer.id
        assert review.notes == "已独立检查边界数据"
        assert owner.id != reviewer.id
    finally:
        cleanup(engine, db)


def test_test_package_upload_rejects_invalid_digest_without_persisting(tmp_path, monkeypatch):
    from app.domain_models import TestPackage

    monkeypatch.setattr("app.problem_routes._require_origin_and_csrf", lambda request: None)
    monkeypatch.setenv("TEST_PACKAGE_STORAGE_ROOT", str(tmp_path / "private-tests"))
    engine, db, _owner, client = setup_client("teacher", "invalidpackagedigest")
    try:
        created = client.post("/api/v1/problems", json=payload("invalid-package-problem"))
        assert created.status_code == 201
        problem = db.scalar(select(Problem).where(Problem.slug == "invalid-package-problem"))
        version = db.scalar(select(ProblemVersion).where(ProblemVersion.problem_id == problem.id))
        archive = _test_package_archive(version.id)
        response = client.put(
            f"/api/v1/problems/{problem.slug}/versions/{version.id}/test-package",
            content=archive,
            headers={
                "Content-Type": "application/zip",
                "X-Content-SHA256": "0" * 64,
            },
        )
        assert response.status_code == 422
        assert db.query(TestPackage).count() == 0
    finally:
        cleanup(engine, db)


def test_problem_publication_requires_independent_package_approval(tmp_path, monkeypatch):
    from app.domain_models import TestPackage, TestPackageReview

    monkeypatch.setattr("app.problem_routes._require_origin_and_csrf", lambda request: None)
    monkeypatch.setenv("ALLOW_PROBLEM_PUBLICATION", "true")
    engine, db, owner, client = setup_client("teacher", "publicationowner")
    try:
        created = client.post("/api/v1/problems", json=payload("publication-gate-problem"))
        assert created.status_code == 201
        problem = db.scalar(select(Problem).where(Problem.slug == "publication-gate-problem"))
        version = db.scalar(select(ProblemVersion).where(ProblemVersion.problem_id == problem.id))
        package = TestPackage(
            problem_version_id=version.id,
            storage_key="sha256/aa/" + "a" * 64 + ".zip",
            sha256="a" * 64,
            manifest={"schema_version": 1, "test_count": 1, "total_score": 100},
            status="verified",
            review_status="pending",
        )
        db.add(package)
        db.commit()

        submit_url = f"/api/v1/problems/{problem.slug}/versions/{version.id}/submit-review"
        publish_url = f"/api/v1/problems/{problem.slug}/versions/{version.id}/publish"
        pending = client.post(submit_url)
        assert pending.status_code == 409

        reviewer = create_actor(db, "publicationreviewer", "teacher")
        db.add(
            TestPackageReview(
                test_package_id=package.id,
                reviewer_id=reviewer.id,
                decision="approved",
                notes="独立审核通过",
            )
        )
        package.review_status = "approved"
        db.commit()

        submitted = client.post(submit_url)
        assert submitted.status_code == 200
        assert submitted.json()["version_status"] == "review"
        assert submitted.json()["problem_status"] == "review"

        student = create_actor(db, "publicationstudent", "student")
        app.dependency_overrides[get_authenticated_user] = lambda: student
        hidden = client.get(f"/api/v1/problems/{problem.slug}")
        assert hidden.status_code == 404

        app.dependency_overrides[get_authenticated_user] = lambda: owner
        denied = client.post(publish_url)
        assert denied.status_code == 403

        admin = create_actor(db, "publicationadmin", "admin")
        app.dependency_overrides[get_authenticated_user] = lambda: admin
        published = client.post(publish_url)
        assert published.status_code == 200
        assert published.json()["version_status"] == "published"
        assert published.json()["problem_status"] == "published"

        app.dependency_overrides[get_authenticated_user] = lambda: student
        visible = client.get(f"/api/v1/problems/{problem.slug}")
        assert visible.status_code == 200
        assert visible.json()["version_id"] == str(version.id)
    finally:
        cleanup(engine, db)


def test_rejected_latest_package_review_blocks_submission_for_publication(monkeypatch):
    from app.domain_models import TestPackage, TestPackageReview

    monkeypatch.setattr("app.problem_routes._require_origin_and_csrf", lambda request: None)
    engine, db, _owner, client = setup_client("teacher", "rejectedpackageowner")
    try:
        created = client.post("/api/v1/problems", json=payload("rejected-package-problem"))
        assert created.status_code == 201
        problem = db.scalar(select(Problem).where(Problem.slug == "rejected-package-problem"))
        version = db.scalar(select(ProblemVersion).where(ProblemVersion.problem_id == problem.id))
        package = TestPackage(
            problem_version_id=version.id,
            storage_key="sha256/bb/" + "b" * 64 + ".zip",
            sha256="b" * 64,
            manifest={"schema_version": 1, "test_count": 1, "total_score": 100},
            status="verified",
            review_status="rejected",
        )
        reviewer = create_actor(db, "rejectedpackagereviewer", "teacher")
        db.add(package)
        db.flush()
        db.add(
            TestPackageReview(
                test_package_id=package.id,
                reviewer_id=reviewer.id,
                decision="approved",
                notes="先前审核",
            )
        )
        db.add(
            TestPackageReview(
                test_package_id=package.id,
                reviewer_id=reviewer.id,
                decision="rejected",
                notes="后续复核发现问题",
            )
        )
        db.commit()

        response = client.post(
            f"/api/v1/problems/{problem.slug}/versions/{version.id}/submit-review"
        )
        assert response.status_code == 409
        assert db.get(ProblemVersion, version.id).status == "draft"
    finally:
        cleanup(engine, db)


def test_problem_publication_is_disabled_until_runner_release_gates_pass(monkeypatch):
    monkeypatch.setattr("app.problem_routes._require_origin_and_csrf", lambda request: None)
    monkeypatch.delenv("ALLOW_PROBLEM_PUBLICATION", raising=False)
    engine, db, _admin, client = setup_client("admin", "publicationdisabledadmin")
    try:
        created = client.post("/api/v1/problems", json=payload("publication-disabled-problem"))
        assert created.status_code == 201
        problem = db.scalar(select(Problem).where(Problem.slug == "publication-disabled-problem"))
        version = db.scalar(select(ProblemVersion).where(ProblemVersion.problem_id == problem.id))
        problem.status = "review"
        version.status = "review"
        db.commit()

        response = client.post(f"/api/v1/problems/{problem.slug}/versions/{version.id}/publish")
        assert response.status_code == 503
        assert "isolated Runner" in response.json()["detail"]
    finally:
        cleanup(engine, db)


def test_problem_list_batches_latest_version_lookup_and_preserves_visibility():
    engine, db, teacher, client = setup_client("teacher", "batchedproblemteacher")
    try:
        own = Problem(
            slug="owned-draft",
            title="自己的草稿",
            owner_id=teacher.id,
            status="draft",
        )
        other_owner = create_actor(db, "otherproblemteacher", "teacher")
        other = Problem(
            slug="other-published",
            title="其他教师的已发布题目",
            owner_id=other_owner.id,
            status="published",
        )
        db.add_all([own, other])
        db.flush()
        db.add_all(
            [
                ProblemVersion(
                    problem_id=own.id,
                    version=1,
                    statement_md="自己的旧版本",
                    input_format="输入",
                    output_format="输出",
                    constraints_text="范围",
                    status="draft",
                ),
                ProblemVersion(
                    problem_id=own.id,
                    version=2,
                    statement_md="自己的最新草稿",
                    input_format="输入",
                    output_format="输出",
                    constraints_text="范围",
                    knowledge_point_ids=["beginner.cpp.constants_variables"],
                    status="draft",
                ),
                ProblemVersion(
                    problem_id=other.id,
                    version=1,
                    statement_md="其他教师的已发布版本",
                    input_format="输入",
                    output_format="输出",
                    constraints_text="范围",
                    knowledge_point_ids=["beginner.cpp.input_output"],
                    status="published",
                ),
                ProblemVersion(
                    problem_id=other.id,
                    version=2,
                    statement_md="其他教师尚未发布的版本",
                    input_format="输入",
                    output_format="输出",
                    constraints_text="范围",
                    status="draft",
                ),
            ]
        )
        db.flush()
        latest_own_version = db.scalar(
            select(ProblemVersion).where(
                ProblemVersion.problem_id == own.id,
                ProblemVersion.version == 2,
            )
        )
        db.add(
            TestPackage(
                problem_version_id=latest_own_version.id,
                storage_key="sha256/cc/" + "c" * 64 + ".zip",
                sha256="c" * 64,
                manifest={"schema_version": 1, "test_count": 2, "total_score": 100},
                status="verified",
                review_status="approved",
            )
        )
        db.commit()

        version_queries = []

        def record_version_query(_conn, _cursor, statement, _parameters, _context, _many):
            normalized = statement.lower()
            if "from problem_versions" in normalized:
                version_queries.append(statement)

        event.listen(engine, "before_cursor_execute", record_version_query)
        response = client.get("/api/v1/problems")
        event.remove(engine, "before_cursor_execute", record_version_query)

        assert response.status_code == 200
        versions = {item["slug"]: item["latest_version"] for item in response.json()}
        assert versions == {"other-published": 1, "owned-draft": 2}
        mappings = {item["slug"]: item["knowledge_point_ids"] for item in response.json()}
        assert mappings == {
            "other-published": ["beginner.cpp.input_output"],
            "owned-draft": ["beginner.cpp.constants_variables"],
        }
        workflow = {item["slug"]: item for item in response.json()}
        assert workflow["owned-draft"]["latest_version_status"] == "draft"
        assert workflow["owned-draft"]["test_package_status"] == "verified"
        assert workflow["owned-draft"]["test_package_review_status"] == "approved"
        assert workflow["other-published"]["test_package_status"] is None
        assert workflow["other-published"]["test_package_review_status"] is None
        assert len(version_queries) == 1
    finally:
        cleanup(engine, db)


def test_problem_memory_limit_is_bounded_by_api_and_database(monkeypatch):
    monkeypatch.setattr("app.problem_routes._require_origin_and_csrf", lambda request: None)
    engine, db, _teacher, client = setup_client("teacher", "memorylimitteacher")
    try:
        too_large = payload("memory-limit-too-large")
        too_large["memory_limit_mb"] = 4097
        rejected_create = client.post("/api/v1/problems", json=too_large)
        assert rejected_create.status_code == 422
        assert db.query(Problem).count() == 0

        at_limit = payload("memory-limit-boundary")
        at_limit["memory_limit_mb"] = 4096
        accepted_boundary = client.post("/api/v1/problems", json=at_limit)
        assert accepted_boundary.status_code == 201
        boundary_problem = db.scalar(select(Problem).where(Problem.slug == "memory-limit-boundary"))
        boundary_version = db.scalar(
            select(ProblemVersion).where(ProblemVersion.problem_id == boundary_problem.id)
        )
        assert boundary_version.memory_limit_mb == 4096

        created = client.post("/api/v1/problems", json=payload("memory-limit-problem"))
        assert created.status_code == 201
        problem = db.scalar(select(Problem).where(Problem.slug == "memory-limit-problem"))

        rejected_revision = client.post(
            "/api/v1/problems/memory-limit-problem/versions",
            json={
                "statement_md": "新版本",
                "input_format": "输入",
                "output_format": "输出",
                "constraints_text": "范围",
                "samples": [{"input": "1", "output": "1"}],
                "memory_limit_mb": 4097,
            },
        )
        assert rejected_revision.status_code == 422
        assert db.query(ProblemVersion).filter_by(problem_id=problem.id).count() == 1

        db.add(
            ProblemVersion(
                problem_id=problem.id,
                version=2,
                statement_md="越界版本",
                input_format="输入",
                output_format="输出",
                constraints_text="范围",
                memory_limit_mb=4097,
            )
        )
        try:
            db.flush()
        except IntegrityError:
            db.rollback()
        else:
            db.rollback()
            raise AssertionError("Database must reject memory limits above 4096 MiB")
    finally:
        cleanup(engine, db)


def test_problem_revision_rejects_duplicate_knowledge_point_ids(monkeypatch):
    monkeypatch.setattr("app.problem_routes._require_origin_and_csrf", lambda request: None)
    engine, db, _teacher, client = setup_client("teacher", "duplicateknowledgepointrevision")
    try:
        created = client.post("/api/v1/problems", json=payload("duplicate-knowledge-revision"))
        assert created.status_code == 201

        response = client.post(
            "/api/v1/problems/duplicate-knowledge-revision/versions",
            json={
                "statement_md": "重复知识点映射的新版本",
                "input_format": "输入",
                "output_format": "输出",
                "constraints_text": "范围",
                "samples": [{"input": "1", "output": "1"}],
                "knowledge_point_ids": [
                    "beginner.cpp.constants_variables",
                    "beginner.cpp.constants_variables",
                ],
            },
        )

        assert response.status_code == 422
        assert db.query(ProblemVersion).count() == 1
    finally:
        cleanup(engine, db)

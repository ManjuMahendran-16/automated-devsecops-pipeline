"""
Unit tests for database models — exercising the seed logic and
relationships used across the dashboard, security, and logs pages.
"""
from app.models import PipelineRun, SecurityFinding, PipelineLog, Deployment
from app.seed import seed_if_empty


def test_seed_creates_pipeline_runs(app, db):
    seed_if_empty()
    assert PipelineRun.query.count() == 5


def test_seed_is_idempotent(app, db):
    seed_if_empty()
    first_count = PipelineRun.query.count()
    seed_if_empty()  # should be a no-op the second time
    assert PipelineRun.query.count() == first_count


def test_pipeline_run_to_dict(app, db):
    seed_if_empty()
    run = PipelineRun.query.first()
    data = run.to_dict()
    assert "commit_sha" in data
    assert "status" in data
    assert len(data["commit_sha"]) == 7  # truncated short SHA


def test_security_findings_linked_to_run(app, db):
    seed_if_empty()
    findings = SecurityFinding.query.all()
    assert len(findings) > 0
    for f in findings:
        assert f.pipeline_run_id is not None
        assert f.severity in ("critical", "high", "medium", "low")


def test_deployment_has_valid_status(app, db):
    seed_if_empty()
    deploys = Deployment.query.all()
    assert len(deploys) > 0
    for d in deploys:
        assert d.status in ("pending", "live", "rolled_back", "failed")
        assert d.health in ("healthy", "degraded", "down", "unknown")


def test_pipeline_logs_ordered_by_timestamp(app, db):
    seed_if_empty()
    run = PipelineRun.query.first()
    logs = PipelineLog.query.filter_by(pipeline_run_id=run.id).order_by(
        PipelineLog.timestamp.asc()
    ).all()
    assert len(logs) > 0
    timestamps = [log.timestamp for log in logs]
    assert timestamps == sorted(timestamps)
"""
Unit tests for database models — exercising the seed logic and
relationships used across the dashboard, security, and logs pages.
"""
from app.models import PipelineRun, SecurityFinding, PipelineLog, Deployment
from app.seed import seed_if_empty


def test_seed_creates_pipeline_runs(app, db):
    seed_if_empty()
    assert PipelineRun.query.count() == 5


def test_seed_is_idempotent(app, db):
    seed_if_empty()
    first_count = PipelineRun.query.count()
    seed_if_empty()  # should be a no-op the second time
    assert PipelineRun.query.count() == first_count


def test_pipeline_run_to_dict(app, db):
    seed_if_empty()
    run = PipelineRun.query.first()
    data = run.to_dict()
    assert "commit_sha" in data
    assert "status" in data
    assert len(data["commit_sha"]) == 7  # truncated short SHA


def test_security_findings_linked_to_run(app, db):
    seed_if_empty()
    findings = SecurityFinding.query.all()
    assert len(findings) > 0
    for f in findings:
        assert f.pipeline_run_id is not None
        assert f.severity in ("critical", "high", "medium", "low")


def test_deployment_has_valid_status(app, db):
    seed_if_empty()
    deploys = Deployment.query.all()
    assert len(deploys) > 0
    for d in deploys:
        assert d.status in ("pending", "live", "rolled_back", "failed")
        assert d.health in ("healthy", "degraded", "down", "unknown")


def test_pipeline_logs_ordered_by_timestamp(app, db):
    seed_if_empty()
    run = PipelineRun.query.first()
    logs = PipelineLog.query.filter_by(pipeline_run_id=run.id).order_by(
        PipelineLog.timestamp.asc()
    ).all()
    assert len(logs) > 0
    timestamps = [log.timestamp for log in logs]
    assert timestamps == sorted(timestamps)


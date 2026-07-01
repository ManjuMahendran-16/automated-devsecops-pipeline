"""
Seeds the database with demo data on first run, so the dashboard/logs/
security pages have something meaningful to display out of the box.
"""
import random
from datetime import datetime, timedelta
from app.extensions import db
from app.models import PipelineRun, SecurityFinding, PipelineLog, Deployment


SAMPLE_PACKAGES = [
    "flask", "jinja2", "werkzeug", "requests", "urllib3",
    "sqlalchemy", "psycopg2-binary", "gunicorn", "pyyaml",
]

SAMPLE_FINDINGS = [
    ("snyk", "high", "requests", "Improper Certificate Validation", "2.31.0"),
    ("snyk", "medium", "jinja2", "Cross-Site Scripting (XSS)", "3.1.3"),
    ("trivy", "critical", "openssl", "Heap Buffer Overflow (CVE-2023-5678)", "3.1.4-r0"),
    ("trivy", "low", "busybox", "Information Exposure", "1.36.1-r2"),
    ("snyk", "medium", "urllib3", "Denial of Service (DoS)", "2.2.1"),
]

LOG_TEMPLATES = [
    ("INFO", "build", "Checking out commit from GitHub..."),
    ("INFO", "build", "Installing dependencies via pip..."),
    ("INFO", "test", "Running pytest suite (12 tests)..."),
    ("INFO", "test", "All unit tests passed."),
    ("INFO", "scan", "Running Snyk dependency scan..."),
    ("WARN", "scan", "2 medium-severity vulnerabilities found."),
    ("INFO", "scan", "Running Trivy container image scan..."),
    ("INFO", "build", "Building Docker image: devsecops-app:latest"),
    ("INFO", "deploy", "Pushing image to registry..."),
    ("INFO", "deploy", "Deploying to Render..."),
    ("INFO", "deploy", "Health check passed. Deployment live."),
]


def seed_if_empty():
    """Populate demo data only if the pipeline_runs table is empty."""
    if PipelineRun.query.first():
        return  # already seeded

    try:
        _do_seed()
        db.session.commit()
    except Exception:
        # Another worker process won the race and seeded first — that's
        # fine, just discard our half-built transaction and move on.
        db.session.rollback()


def _do_seed():
    now = datetime.utcnow()

    for i in range(5):
        started = now - timedelta(hours=(5 - i) * 3)
        status = "success" if i < 4 else "running"
        stage = "done" if status == "success" else "scan"
        duration = random.randint(95, 240) if status == "success" else None

        run = PipelineRun(
            commit_sha=f"{random.getrandbits(32):08x}{'a' * 32}"[:40],
            branch="main",
            triggered_by="github-actions",
            status=status,
            stage=stage,
            started_at=started,
            finished_at=started + timedelta(seconds=duration) if duration else None,
            duration_seconds=duration,
        )
        db.session.add(run)
        db.session.flush()  # get run.id

        # logs
        log_time = started
        for level, stg, msg in LOG_TEMPLATES:
            log_time += timedelta(seconds=random.randint(3, 15))
            db.session.add(PipelineLog(
                pipeline_run_id=run.id,
                level=level,
                stage=stg,
                message=msg,
                timestamp=log_time,
            ))

        # security findings (only on a couple of runs, to feel realistic)
        if i % 2 == 0:
            for scanner, sev, pkg, title, fixed in random.sample(SAMPLE_FINDINGS, k=2):
                db.session.add(SecurityFinding(
                    pipeline_run_id=run.id,
                    scanner=scanner,
                    severity=sev,
                    package=pkg,
                    title=title,
                    fixed_in=fixed,
                    created_at=started + timedelta(minutes=2),
                ))

        # deployment (only for successful runs)
        if status == "success":
            db.session.add(Deployment(
                pipeline_run_id=run.id,
                environment="production",
                target="render",
                version=f"1.0.{i}",
                status="live" if i == 3 else "rolled_back" if i == 1 else "live",
                health="healthy" if i != 1 else "degraded",
                deployed_at=started + timedelta(seconds=duration or 120),
            ))

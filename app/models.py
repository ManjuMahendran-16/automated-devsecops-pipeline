"""
SQLAlchemy models for pipeline runs, security scan findings, and logs.
"""
from datetime import datetime
from app.extensions import db


class PipelineRun(db.Model):
    """A single CI/CD pipeline execution (one per commit/build)."""

    __tablename__ = "pipeline_runs"

    id = db.Column(db.Integer, primary_key=True)
    commit_sha = db.Column(db.String(40), nullable=False)
    branch = db.Column(db.String(120), default="main")
    triggered_by = db.Column(db.String(120), default="github-actions")
    status = db.Column(db.String(20), default="running")  # running | success | failed
    stage = db.Column(db.String(40), default="build")      # build | test | scan | deploy | done
    started_at = db.Column(db.DateTime, default=datetime.utcnow)
    finished_at = db.Column(db.DateTime, nullable=True)
    duration_seconds = db.Column(db.Integer, nullable=True)

    findings = db.relationship(
        "SecurityFinding", backref="pipeline_run", lazy=True, cascade="all, delete-orphan"
    )
    logs = db.relationship(
        "PipelineLog", backref="pipeline_run", lazy=True, cascade="all, delete-orphan"
    )

    def to_dict(self):
        return {
            "id": self.id,
            "commit_sha": self.commit_sha[:7],
            "branch": self.branch,
            "triggered_by": self.triggered_by,
            "status": self.status,
            "stage": self.stage,
            "started_at": self.started_at.strftime("%Y-%m-%d %H:%M:%S") if self.started_at else None,
            "duration_seconds": self.duration_seconds,
        }


class SecurityFinding(db.Model):
    """A vulnerability/issue reported by Snyk or Trivy for a given pipeline run."""

    __tablename__ = "security_findings"

    id = db.Column(db.Integer, primary_key=True)
    pipeline_run_id = db.Column(db.Integer, db.ForeignKey("pipeline_runs.id"), nullable=False)
    scanner = db.Column(db.String(20), nullable=False)       # snyk | trivy
    severity = db.Column(db.String(20), nullable=False)      # critical | high | medium | low
    package = db.Column(db.String(120), nullable=False)
    title = db.Column(db.String(255), nullable=False)
    fixed_in = db.Column(db.String(50), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "scanner": self.scanner,
            "severity": self.severity,
            "package": self.package,
            "title": self.title,
            "fixed_in": self.fixed_in,
        }


class PipelineLog(db.Model):
    """A single log line emitted during a pipeline run, for the Logs page."""

    __tablename__ = "pipeline_logs"

    id = db.Column(db.Integer, primary_key=True)
    pipeline_run_id = db.Column(db.Integer, db.ForeignKey("pipeline_runs.id"), nullable=False)
    level = db.Column(db.String(10), default="INFO")  # INFO | WARN | ERROR
    stage = db.Column(db.String(40), default="build")
    message = db.Column(db.String(500), nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "level": self.level,
            "stage": self.stage,
            "message": self.message,
            "timestamp": self.timestamp.strftime("%H:%M:%S") if self.timestamp else None,
        }


class Deployment(db.Model):
    """A deployment record for the Deployment Status page."""

    __tablename__ = "deployments"

    id = db.Column(db.Integer, primary_key=True)
    pipeline_run_id = db.Column(db.Integer, db.ForeignKey("pipeline_runs.id"), nullable=True)
    environment = db.Column(db.String(40), default="production")  # staging | production
    target = db.Column(db.String(40), default="render")            # render | aws
    version = db.Column(db.String(20), nullable=False)
    status = db.Column(db.String(20), default="pending")  # pending | live | rolled_back | failed
    health = db.Column(db.String(20), default="unknown")  # healthy | degraded | down
    deployed_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "environment": self.environment,
            "target": self.target,
            "version": self.version,
            "status": self.status,
            "health": self.health,
            "deployed_at": self.deployed_at.strftime("%Y-%m-%d %H:%M:%S") if self.deployed_at else None,
        }


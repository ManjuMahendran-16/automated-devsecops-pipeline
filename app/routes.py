"""
Main blueprint: Home, Dashboard, Security Scan, Deployment Status,
Logs, Health Check, and Monitoring pages.
"""
import time
from datetime import datetime
from flask import Blueprint, render_template, jsonify, current_app
from sqlalchemy import func
from app.extensions import db
from app.models import PipelineRun, SecurityFinding, PipelineLog, Deployment

main_bp = Blueprint("main", __name__)

START_TIME = time.time()


# ─────────────────────────────────────────────────────────────
# 🏠 Home Page
# ─────────────────────────────────────────────────────────────
@main_bp.route("/")
def home():
    total_runs = PipelineRun.query.count()
    successful = PipelineRun.query.filter_by(status="success").count()
    success_rate = round((successful / total_runs) * 100, 1) if total_runs else 0
    latest_deploy = Deployment.query.order_by(Deployment.deployed_at.desc()).first()

    return render_template(
        "home.html",
        total_runs=total_runs,
        success_rate=success_rate,
        latest_deploy=latest_deploy,
        app_version=current_app.config["APP_VERSION"],
    )


# ─────────────────────────────────────────────────────────────
# 📊 Dashboard
# ─────────────────────────────────────────────────────────────
@main_bp.route("/dashboard")
def dashboard():
    runs = PipelineRun.query.order_by(PipelineRun.started_at.desc()).limit(10).all()

    total = PipelineRun.query.count()
    success = PipelineRun.query.filter_by(status="success").count()
    failed = PipelineRun.query.filter_by(status="failed").count()
    running = PipelineRun.query.filter_by(status="running").count()

    avg_duration = db.session.query(func.avg(PipelineRun.duration_seconds)).filter(
        PipelineRun.duration_seconds.isnot(None)
    ).scalar()
    avg_duration = round(avg_duration) if avg_duration else 0

    findings_count = SecurityFinding.query.count()
    critical_count = SecurityFinding.query.filter_by(severity="critical").count()

    return render_template(
        "dashboard.html",
        runs=runs,
        total=total,
        success=success,
        failed=failed,
        running=running,
        avg_duration=avg_duration,
        findings_count=findings_count,
        critical_count=critical_count,
    )


# ─────────────────────────────────────────────────────────────
# 🛡️ Security Scan Page
# ─────────────────────────────────────────────────────────────
@main_bp.route("/security")
def security():
    findings = (
        SecurityFinding.query.order_by(SecurityFinding.created_at.desc()).limit(50).all()
    )

    severity_order = {"critical": 0, "high": 1, "medium": 2, "low": 3}
    findings = sorted(findings, key=lambda f: severity_order.get(f.severity, 99))

    counts = {
        "critical": sum(1 for f in findings if f.severity == "critical"),
        "high": sum(1 for f in findings if f.severity == "high"),
        "medium": sum(1 for f in findings if f.severity == "medium"),
        "low": sum(1 for f in findings if f.severity == "low"),
    }

    return render_template("security.html", findings=findings, counts=counts)


# ─────────────────────────────────────────────────────────────
# 🚀 Deployment Status Page
# ─────────────────────────────────────────────────────────────
@main_bp.route("/deployments")
def deployments():
    deploys = Deployment.query.order_by(Deployment.deployed_at.desc()).all()
    current = deploys[0] if deploys else None
    return render_template("deployments.html", deploys=deploys, current=current)


# ─────────────────────────────────────────────────────────────
# 📝 Logs Page
# ─────────────────────────────────────────────────────────────
@main_bp.route("/logs")
def logs():
    latest_run = PipelineRun.query.order_by(PipelineRun.started_at.desc()).first()
    log_entries = []
    if latest_run:
        log_entries = (
            PipelineLog.query.filter_by(pipeline_run_id=latest_run.id)
            .order_by(PipelineLog.timestamp.asc())
            .all()
        )
    return render_template("logs.html", run=latest_run, logs=log_entries)


# ─────────────────────────────────────────────────────────────
# ❤️ Health Check Page  (also exposes JSON for uptime monitors / Render)
# ─────────────────────────────────────────────────────────────
@main_bp.route("/health")
def health():
    db_ok = True
    db_error = None
    try:
        db.session.execute(db.text("SELECT 1"))
    except Exception as exc:  # pragma: no cover
        db_ok = False
        db_error = str(exc)

    uptime_seconds = int(time.time() - START_TIME)
    status = "healthy" if db_ok else "degraded"

    payload = {
        "status": status,
        "database": "connected" if db_ok else "unavailable",
        "uptime_seconds": uptime_seconds,
        "version": current_app.config["APP_VERSION"],
        "timestamp": datetime.utcnow().isoformat() + "Z",
    }
    if db_error:
        payload["error"] = db_error

    if "application/json" in (
        __import__("flask").request.headers.get("Accept", "")
    ):
        return jsonify(payload), 200 if db_ok else 503

    return render_template("health.html", **payload, uptime_human=_humanize(uptime_seconds))


@main_bp.route("/health.json")
def health_json():
    """Dedicated JSON endpoint — what Render / uptime monitors should hit."""
    db_ok = True
    try:
        db.session.execute(db.text("SELECT 1"))
    except Exception:
        db_ok = False

    return jsonify({
        "status": "healthy" if db_ok else "degraded",
        "database": "connected" if db_ok else "unavailable",
        "uptime_seconds": int(time.time() - START_TIME),
        "version": current_app.config["APP_VERSION"],
    }), 200 if db_ok else 503


# ─────────────────────────────────────────────────────────────
# 📈 Monitoring Dashboard
# ─────────────────────────────────────────────────────────────
@main_bp.route("/monitoring")
def monitoring():
    runs = PipelineRun.query.order_by(PipelineRun.started_at.asc()).all()
    duration_series = [
        {"label": r.started_at.strftime("%H:%M") if r.started_at else "", "value": r.duration_seconds or 0}
        for r in runs if r.duration_seconds
    ]

    severity_totals = {
        sev: SecurityFinding.query.filter_by(severity=sev).count()
        for sev in ["critical", "high", "medium", "low"]
    }

    latest_deploy = Deployment.query.order_by(Deployment.deployed_at.desc()).first()
    uptime_seconds = int(time.time() - START_TIME)

    return render_template(
        "monitoring.html",
        duration_series=duration_series,
        severity_totals=severity_totals,
        latest_deploy=latest_deploy,
        uptime_human=_humanize(uptime_seconds),
    )


# ─────────────────────────────────────────────────────────────
# helpers
# ─────────────────────────────────────────────────────────────
def _humanize(seconds: int) -> str:
    mins, secs = divmod(seconds, 60)
    hours, mins = divmod(mins, 60)
    if hours:
        return f"{hours}h {mins}m"
    if mins:
        return f"{mins}m {secs}s"
    return f"{secs}s"


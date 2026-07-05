Automated DevSecOps Pipeline
A Flask web console demonstrating a fully automated CI/CD pipeline with
shift-left security scanning, containerized deployment, and live monitoring.
Student: Manju Mahendran  |  Reg No: 23MCA5269  |  MCA
College: Bharathiar University, Coimbatore
---
What this project demonstrates
A working Flask application backed by PostgreSQL, containerized with Docker,
tested and security-scanned automatically on every push via GitHub Actions,
and deployed to Render — with a 7-page console to observe the whole pipeline.
Page	Route	Purpose
🏠 Home	`/`	Project overview and key stats
📊 Dashboard	`/dashboard`	Pipeline run history and summary metrics
🛡️ Security Scan	`/security`	Snyk + Trivy vulnerability findings
🚀 Deployment Status	`/deployments`	Current and historical deployments
📝 Logs	`/logs`	Live log output from the latest pipeline run
❤️ Health Check	`/health` (+ `/health.json`)	Liveness/readiness probe for Render
📈 Monitoring	`/monitoring`	Build duration trends + security posture
---
Tech Stack
Backend: Python 3.11, Flask, Flask-SQLAlchemy
Database: PostgreSQL 16
Frontend: Server-rendered Jinja2 templates, vanilla CSS/JS (no framework)
Containerization: Docker (multi-stage build), Docker Compose
CI/CD: GitHub Actions
Security Scanning: Snyk (dependency/SAST), Trivy (container image)
Testing: Pytest, flake8
Deployment Target: Render
---
Project Structure
```
.
├── app/
│   ├── __init__.py          # Flask app factory
│   ├── extensions.py        # SQLAlchemy instance
│   ├── models.py            # PipelineRun, SecurityFinding, PipelineLog, Deployment
│   ├── routes.py            # All 7 page routes + health JSON endpoint
│   ├── seed.py               # Demo data seeding on first run
│   ├── templates/           # Jinja2 templates (base + 7 pages)
│   └── static/
│       ├── css/style.css    # Terminal/console-themed design system
│       └── js/main.js       # Log auto-scroll + chart animations
├── tests/
│   ├── conftest.py          # Pytest fixtures (in-memory SQLite)
│   ├── test_routes.py       # Route/integration tests for all pages
│   └── test_models.py       # Model + seed logic unit tests
├── .github/workflows/
│   └── ci-cd.yml            # Build → Test → Scan → Build Image → Deploy
├── Dockerfile                # Multi-stage build, non-root user, healthcheck
├── docker-compose.yml        # Local dev: app + Postgres
├── render.yaml                # One-click Render Blueprint
├── requirements.txt
├── requirements-dev.txt
├── .env.example
└── run.py                     # Local/gunicorn entry point
```
---
Running Locally (Docker — recommended)
```bash
# 1. Clone and enter the project
git clone <your-repo-url>
cd devsecops-pipeline

# 2. Copy environment template
cp .env.example .env

# 3. Build and start app + Postgres
docker compose up --build

# 4. Open the console
# http://localhost:5000
```
The database tables and demo data are created automatically on first boot.
---
Running Locally (without Docker)
Requires Python 3.11+ and a running PostgreSQL instance.
```bash
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

pip install -r requirements-dev.txt

cp .env.example .env
# edit .env if your local Postgres uses different credentials

python run.py
# → http://localhost:5000
```
---
Running Tests
```bash
pip install -r requirements-dev.txt
pytest -v --cov=app tests/
```
Tests use an in-memory SQLite database, so no live Postgres is required to
run the suite.
---
Linting
```bash
flake8 app run.py
```
---
CI/CD Pipeline (GitHub Actions)
Defined in `.github/workflows/ci-cd.yml`. Stages:
Build & Test — installs dependencies, runs `flake8`, runs `pytest` against a Postgres service container.
Security Scan — runs Snyk against `requirements.txt`, builds the Docker image, then scans it with Trivy for CRITICAL/HIGH CVEs.
Build & Push Image — builds the final Docker image and pushes it to GitHub Container Registry (GHCR), tagged with the commit SHA and `latest`.
Deploy — triggers a Render deploy hook, waits for the service to boot, then verifies `/health.json` returns `200`.
Required GitHub Secrets
Secret	Purpose
`SNYK_TOKEN`	Auth token for Snyk dependency scanning
`RENDER_DEPLOY_HOOK_URL`	Render's deploy webhook URL for this service
`RENDER_APP_URL`	Your live Render URL, used for the post-deploy health check
(`GITHUB_TOKEN` is provided automatically by GitHub Actions.)
---
Deploying to Render
Option A — Blueprint (recommended):
Push this repo to GitHub.
On Render: New + → Blueprint → select this repo.
Render reads `render.yaml` and provisions the web service + PostgreSQL database automatically.
Option B — Manual:
Create a new PostgreSQL instance on Render, copy its connection string.
Create a new Web Service, connect this repo, runtime = Docker.
Set environment variables: `DATABASE_URL`, `SECRET_KEY`, `APP_ENV=production`.
Set health check path to `/health.json`.
Deploy.
---
Testing Methods Used
Method	Tool	What it covers
Static Analysis	flake8	Style & syntax issues before build
Unit Testing	Pytest	Models, seed logic, route responses
Integration Testing	Pytest + Flask test client	Full request/response cycle per page
Security Testing	Snyk + Trivy	Dependency CVEs + container image CVEs
Post-Deployment Health Check	`/health.json`	Verifies live service after each deploy
Manual Smoke Testing	—	Final manual check of the live Render URL
---
Future Enhancements
Multi-cloud deployment (AWS / GCP alongside Render)
AI-based anomaly detection on pipeline logs
Performance/load testing stage (k6 or JMeter)
Full observability stack (Prometheus + Grafana)
DAST scanning (OWASP ZAP) against the deployed service
Mobile dashboard for pipeline status

## Live Demo
Deployed at: https://automated-devsecops-pipeline.onrender.com

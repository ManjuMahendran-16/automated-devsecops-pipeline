"""
Unit tests for all 7 pages + the health JSON endpoint.
Run with: pytest -v
"""


def test_home_page(client):
    resp = client.get("/")
    assert resp.status_code == 200
    assert b"Ship faster" in resp.data


def test_dashboard_page(client):
    resp = client.get("/dashboard")
    assert resp.status_code == 200
    assert b"Dashboard" in resp.data


def test_security_page(client):
    resp = client.get("/security")
    assert resp.status_code == 200
    assert b"Security Scan Report" in resp.data


def test_deployments_page(client):
    resp = client.get("/deployments")
    assert resp.status_code == 200
    assert b"Deployment Status" in resp.data


def test_logs_page(client):
    resp = client.get("/logs")
    assert resp.status_code == 200
    assert b"Logs" in resp.data


def test_health_page_html(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert b"Health Check" in resp.data


def test_health_json_endpoint(client):
    resp = client.get("/health.json")
    assert resp.status_code in (200, 503)
    data = resp.get_json()
    assert "status" in data
    assert "database" in data
    assert "uptime_seconds" in data


def test_monitoring_page(client):
    resp = client.get("/monitoring")
    assert resp.status_code == 200
    assert b"Monitoring Dashboard" in resp.data


def test_404_for_unknown_route(client):
    resp = client.get("/this-route-does-not-exist")
    assert resp.status_code == 404


from fastapi.testclient import TestClient

HIDDEN = ("systemPrompt", "fewShots", "model")


def test_health(client: TestClient) -> None:
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"
    assert res.json()["specsLoaded"] == 1
    assert res.json()["cacheReady"] is True


def test_security_headers(client: TestClient) -> None:
    res = client.get("/health")
    assert res.headers["x-content-type-options"] == "nosniff"
    assert res.headers["x-frame-options"] == "DENY"
    assert res.headers["referrer-policy"] == "strict-origin-when-cross-origin"


def test_health_db_failure_503(client: TestClient) -> None:
    client.app.state.store.close()  # type: ignore[attr-defined]
    res = client.get("/health")
    assert res.status_code == 503
    assert res.json() == {"status": "degraded", "specsLoaded": 1, "cacheReady": False}


def test_spec_returns_public_fields_only(client: TestClient) -> None:
    res = client.get("/v1/skills/skill-demo/spec")
    assert res.status_code == 200
    body = res.json()
    assert set(body) == {"skillId", "version", "title", "description", "fields", "presets"}
    for key in HIDDEN:
        assert key not in body
    assert "SECRET" not in res.text
    assert body["fields"][2]["maxLength"] == 10


def test_unknown_slug_404(client: TestClient) -> None:
    res = client.get("/v1/skills/nope/spec")
    assert res.status_code == 404
    assert res.json()["code"] == "SPEC_NOT_FOUND"


def test_cors_preflight(client: TestClient) -> None:
    res = client.options(
        "/v1/skills/skill-demo/spec",
        headers={
            "Origin": "https://alkok.dobbymin.cloud",
            "Access-Control-Request-Method": "GET",
        },
    )
    assert res.status_code == 200
    assert res.headers["access-control-allow-origin"] == "https://alkok.dobbymin.cloud"
    assert res.headers["access-control-max-age"] == "86400"


def test_api_docs_are_not_exposed(client: TestClient) -> None:
    for path in ("/docs", "/redoc", "/openapi.json"):
        assert client.get(path).status_code == 404

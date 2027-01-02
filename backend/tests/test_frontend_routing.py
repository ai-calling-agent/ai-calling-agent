from pathlib import Path

from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.main import FrontendFiles


def test_frontend_fallback_does_not_hide_missing_api_or_assets(tmp_path: Path) -> None:
    (tmp_path / "index.html").write_text("frontend shell", encoding="utf-8")
    app = FastAPI()
    app.mount("/", FrontendFiles(directory=tmp_path, html=True))
    client = TestClient(app)

    assert client.get("/test-route").text == "frontend shell"
    assert client.get("/api/unknown").status_code == 404
    assert client.get("/missing.js").status_code == 404
    assert client.post("/test-route").status_code == 405

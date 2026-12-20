import secrets
from fastapi.testclient import TestClient
from private_pos.app import create_app


def test_packaged_ui_and_headers(tmp_path):
    with TestClient(create_app(tmp_path / "ui.db", secrets.token_bytes(32)),
                    base_url="http://127.0.0.1") as client:
        response = client.get("/")
        assert response.status_code == 200
        assert '<title>Private POS</title>' in response.text
        assert "frame-ancestors 'none'" in response.headers["content-security-policy"]
        assert response.headers["x-content-type-options"] == "nosniff"
        assert client.get("/ui/../../database.py").status_code == 404

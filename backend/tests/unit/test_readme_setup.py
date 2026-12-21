import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
README_PATH = REPO_ROOT / "README.md"


def test_readme_declares_unofficial_tool_and_no_game_credentials():
    text = README_PATH.read_text(encoding="utf-8")
    lowered = text.lower()

    assert "không chính thức" in lowered
    assert "gryphline" in lowered
    assert "tài khoản game" in lowered
    assert "cookie" in lowered and "token" in lowered


def test_readme_covers_full_stack_setup_commands():
    text = README_PATH.read_text(encoding="utf-8")

    required_snippets = (
        "docker compose up -d --wait",
        "docker compose down -v",
        "py -3.13 -m venv .venv",
        "pip install -r requirements.txt",
        "alembic upgrade head",
        "uvicorn app.main:app",
        "npm ci",
        "node --test src/lib/api.test.mjs",
        "npm run lint",
        "npm run build",
        "npm run dev",
        "BACKEND_URL",
        "http://127.0.0.1:8000/api/v1/health",
        "http://127.0.0.1:3000",
    )
    for snippet in required_snippets:
        assert snippet in text, f"README.md thiếu hướng dẫn bắt buộc: {snippet}"


def test_readme_relative_file_links_exist():
    text = README_PATH.read_text(encoding="utf-8")
    links = re.findall(r"\[[^\]]+\]\(([^)]+)\)", text)

    relative_links = [
        target.split("#", 1)[0]
        for target in links
        if not target.startswith(("http://", "https://", "#", "mailto:"))
    ]
    assert relative_links, "README.md phải có liên kết tới tài liệu dự án"

    missing = [rel for rel in relative_links if not (REPO_ROOT / rel).exists()]
    assert not missing, f"README.md có liên kết gãy: {missing}"

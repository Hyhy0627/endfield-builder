import shutil
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[3] / "scripts/check_structure.py"


def git(root, *args):
    return subprocess.check_output(["git", *args], cwd=root, text=True).strip()


@pytest.fixture
def repo(tmp_path):
    git(tmp_path, "init", "-q")
    (tmp_path / "scripts").mkdir()
    shutil.copy(SCRIPT, tmp_path / "scripts")
    (tmp_path / "backend/app/algorithms").mkdir(parents=True)
    return tmp_path


def run_check(root):
    return subprocess.run(
        [sys.executable, str(root / "scripts/check_structure.py")],
        cwd=root / "backend",
        capture_output=True,
        text=True,
        encoding="utf-8",
    )


def test_allows_pure_algorithm_example_and_ignored_files(repo):
    (repo / ".gitignore").write_text("generated/\n")
    (repo / "generated").mkdir()
    (repo / "generated/file_old.py").touch()
    (repo / ".env.example").touch()
    (repo / "backend/app/api.py").write_text("import httpx")
    (repo / "backend/app/algorithms/score.py").write_text(
        "from . import models\nimport httpx_helpers\n# import sqlalchemy\n"
        "message = 'from app import api'\nraise RuntimeError()\n"
    )
    git(repo, "add", ".env.example")
    result = run_check(repo)
    assert result.returncode == 0, result.stderr


def test_reports_all_suffixes_for_tracked_and_new_files(repo):
    names = ["score_old.py", "bản sao_copy.ts", "page_FINAL.tsx"]
    for name in names:
        (repo / name).touch()
    git(repo, "add", names[0])
    result = run_check(repo)
    assert result.returncode == 1
    for name in names:
        assert name in result.stderr


def test_detects_index_entries_without_environment_files_on_disk(repo):
    # Dùng blob rỗng trong index của repo tạm, không tạo hay đọc file bí mật.
    empty = subprocess.check_output(
        ["git", "hash-object", "-w", "--stdin"], cwd=repo, input="", text=True
    ).strip()
    for name in (".env", "backend/.env.local"):
        git(repo, "update-index", "--add", "--cacheinfo", "100644", empty, name)
    result = run_check(repo)
    assert result.returncode == 1
    assert ".env:" in result.stderr
    assert ".env.local:" in result.stderr


def test_reports_imports_with_line_numbers_in_nested_modules(repo):
    folder = repo / "backend/app/algorithms/sub"
    folder.mkdir()
    (folder / "score.py").write_text(
        "import math, sqlalchemy.orm as orm\n"
        "from httpx import Client\n"
        "from app import models as m\n"
        "from ...repositories import operators\n"
        "import backend.app.services.score\n"
        "def run():\n    from app.api import routes\n"
    )
    result = run_check(repo)
    assert result.returncode == 1
    expected = {1: "sqlalchemy", 2: "httpx", 3: "models", 4: "repositories", 5: "services", 7: "api"}
    for line, module in expected.items():
        assert any(
            f"score.py:{line}:" in error and module in error
            for error in result.stderr.splitlines()
        )


def test_invalid_python_cannot_pass_silently(repo):
    (repo / "backend/app/algorithms/broken.py").write_text("from app import")
    result = run_check(repo)
    assert result.returncode == 1
    assert "broken.py:1:" in result.stderr

import subprocess
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]


def _run_git(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", *args],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )


def test_required_root_files_and_directories_exist():
    for filename in ("AGENTS.md", ".gitignore", ".env.example", "README.md", "docker-compose.yml"):
        assert (REPO_ROOT / filename).is_file(), f"Thiếu file bắt buộc ở gốc: {filename}"

    for dirname in ("frontend", "backend", "data", "docs", "scripts"):
        assert (REPO_ROOT / dirname).is_dir(), f"Thiếu thư mục khung ở gốc: {dirname}"


def test_git_ignores_env_without_creating_secret_file():
    assert not (REPO_ROOT / ".env").exists(), "Không được để file .env thật trong cây làm việc test"

    check_env = _run_git("check-ignore", "-v", "--no-index", ".env")
    assert check_env.returncode == 0
    assert ".env" in check_env.stdout

    check_env_local = _run_git("check-ignore", "-v", "--no-index", ".env.local")
    assert check_env_local.returncode == 0

    check_agents = _run_git("check-ignore", "-v", "--no-index", ".agents/skills/example/SKILL.md")
    assert check_agents.returncode == 0

    tracked_env = _run_git("ls-files", ".env")
    assert tracked_env.returncode == 0
    assert tracked_env.stdout.strip() == ""


def test_no_forbidden_secret_files_tracked_in_git():
    tracked = _run_git("ls-files")
    assert tracked.returncode == 0
    tracked_files = [line.strip() for line in tracked.stdout.splitlines() if line.strip()]

    forbidden_suffixes = (".pem", ".key", ".p12", ".pfx")
    for rel_path in tracked_files:
        name = Path(rel_path).name
        assert name != ".env"
        assert not (name.startswith(".env.") and name != ".env.example")
        assert not name.endswith(forbidden_suffixes), f"Phát hiện file bí mật bị theo dõi: {rel_path}"

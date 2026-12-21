"""Kiểm tra cấu trúc repo mà không chạy mã nguồn của ứng dụng."""

import ast
import subprocess
import sys
from importlib.util import resolve_name
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ALGORITHMS = Path("backend/app/algorithms")
FORBIDDEN_SUFFIXES = ("_old", "_copy", "_final")
FORBIDDEN_MODULES = {"sqlalchemy", "httpx", "models", "repositories", "services", "api"}


def git_paths(*flags: str) -> set[Path]:
    output = subprocess.check_output(["git", "ls-files", "-z", *flags], cwd=ROOT)
    return {Path(name) for name in output.decode("utf-8").split("\0") if name}


def forbidden(module: str) -> bool:
    local = module.removeprefix("backend.").removeprefix("app.")
    return local.split(".")[0] in FORBIDDEN_MODULES


def check_imports(path: Path) -> list[str]:
    package = ".".join(path.parent.relative_to("backend").parts)
    try:
        tree = ast.parse((ROOT / path).read_bytes(), filename=str(path))
    except SyntaxError as exc:
        return [f"{path}:{exc.lineno}: lỗi cú pháp Python"]

    errors = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            modules = [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom):
            try:
                base = resolve_name("." * node.level + (node.module or ""), package)
            except ImportError:
                errors.append(f"{path}:{node.lineno}: import tương đối vượt gốc package")
                continue
            modules = [f"{base}.{alias.name}" for alias in node.names]
        else:
            continue
        for module in modules:
            if forbidden(module):
                errors.append(f"{path}:{node.lineno}: import bị cấm trong algorithms: {module}")
    return errors


def main() -> int:
    tracked = git_paths("--cached")
    files = tracked | git_paths("--others", "--exclude-standard")
    errors = []
    for path in sorted(files):
        name = path.name.lower()
        if name == ".env" or name.startswith(".env."):
            if path in tracked and name != ".env.example":
                errors.append(f"{path}: Git đang theo dõi file môi trường")
            continue

        source = ROOT / path
        if not source.is_file():
            continue
        if path.stem.lower().endswith(FORBIDDEN_SUFFIXES):
            errors.append(f"{path}: hậu tố tên file bị cấm")
        if path.is_relative_to(ALGORITHMS) and path.suffix == ".py":
            if source.is_symlink() or not source.resolve().is_relative_to(ROOT / ALGORITHMS):
                errors.append(f"{path}: không kiểm tra được liên kết trong algorithms")
            else:
                errors.extend(check_imports(path))

    for error in errors:
        print(error, file=sys.stderr)
    if errors:
        return 1
    print("Cấu trúc hợp lệ (B.1).")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    try:
        sys.exit(main())
    except (OSError, subprocess.CalledProcessError, UnicodeError) as exc:
        print(f"Không thể kiểm tra cấu trúc: {exc}", file=sys.stderr)
        sys.exit(2)

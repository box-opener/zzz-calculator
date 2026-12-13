"""Build a self-contained Windows x64 portable ZIP bundle.

Bundles the official signed Python Windows embeddable distribution, preinstalled
web dependencies from ``pyproject.toml``, the prebuilt ``frontend/dist`` static
assets, ``core/``, ``web/``, and a zero-dependency ``ZZZ-Calculator.bat``
launcher. End users only need to unzip and double-click ``ZZZ-Calculator.bat``.
"""

from __future__ import annotations

import argparse
import hashlib
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tomllib
import urllib.request
import zipfile


DEFAULT_PYTHON_VERSION = "3.12.10"
EMBED_URL_TEMPLATE = (
    "https://www.python.org/ftp/python/{version}/python-{version}-embed-amd64.zip"
)


def read_project_metadata(pyproject_path: Path) -> tuple[str, list[str]]:
    """Return ``(version, web_dependencies)`` from ``pyproject.toml``."""
    data = tomllib.loads(pyproject_path.read_text(encoding="utf-8"))
    project = data["project"]
    version = str(project["version"])
    web_deps = list(project.get("optional-dependencies", {}).get("web", ()))
    if not any(re.match(r"^certifi\b", dep, re.IGNORECASE) for dep in web_deps):
        web_deps.append("certifi")
    return version, web_deps


def build_pth_content(python_version: str) -> str:
    """Return the ``pythonXY._pth`` lines for the embeddable runtime."""
    parts = python_version.split(".")
    if len(parts) < 2 or not all(part.isdigit() for part in parts[:2]):
        raise ValueError(f"Invalid Python version: {python_version!r}")
    xy = f"{parts[0]}{parts[1]}"
    return "\n".join(
        [
            f"python{xy}.zip",
            ".",
            "Lib/site-packages",
            "..",
            "import site",
            "",
        ]
    )


def build_batch_launcher() -> str:
    """Return the ASCII Windows batch launcher script with CRLF line endings."""
    lines = [
        "@echo off",
        "setlocal",
        "chcp 65001 >nul",
        "title ZZZ Calculator",
        'set "ROOT=%~dp0"',
        '"%ROOT%runtime\\python.exe" -X utf8 "%ROOT%launcher.py" %*',
        "if errorlevel 1 (",
        "    echo.",
        "    echo 启动失败，请查看上方提示或 logs\\launcher-error.log。",
        "    pause",
        ")",
        "endlocal",
        "",
    ]
    return "\r\n".join(lines)


def build_portable_readme(tag_label: str) -> str:
    """Return concise UTF-8 usage instructions bundled into the ZIP root."""
    lines = [
        f"ZZZ Calculator {tag_label} - Windows 免安装便携版",
        "================================================",
        "",
        "【使用方法】",
        "1. 请先将本压缩包【完整解压】到任意目录（不要直接在压缩软件里双击运行）。",
        "2. 双击目录中的 ZZZ-Calculator.bat 即可启动并自动打开浏览器。",
        "3. 无需安装 Python，也无需安装 Node.js。",
        "4. 使用期间请保持黑色终端窗口打开；关闭窗口或按 Ctrl+C 即可停止。",
        "",
        "【常用参数（可在终端中运行）】",
        "  ZZZ-Calculator.bat --port 9000     指定起始端口（默认 8000，占用自动顺延）",
        "  ZZZ-Calculator.bat --no-browser    仅启动本地服务，不自动打开浏览器",
        "",
        "【数据与隐私说明】",
        "- 角色方案与米游社资料缓存在浏览器本地存储中（按端口区分，更换端口不互通）。",
        "- 米游社扫码/Cookie 仅在本地程序内存中暂存，不写入磁盘或上传第三方服务器。",
        "- 如遇报错，请查看本目录下 logs\\launcher-error.log。",
        "",
    ]
    return "\r\n".join(lines)


def should_skip_relative_path(rel_path: Path) -> bool:
    """Exclude build caches, legacy 3.2 endgame snapshots, and iCloud conflict copies."""
    parts = rel_path.parts
    if any(part == "__pycache__" for part in parts):
        return True
    name = rel_path.name
    if name.endswith((".pyc", ".pyo", ".DS_Store")):
        return True
    # Exclude macOS iCloud conflict copies such as "file 2.py".
    if re.search(r" \d+(\.[^.]+)?$", name):
        return True
    if len(parts) >= 4 and parts[:4] == ("core", "data", "endgame", "3.2"):
        return True
    return False


def copy_filtered_tree(src_root: Path, dst_root: Path, repo_root: Path) -> None:
    """Copy ``src_root`` into ``dst_root`` while omitting filtered paths."""
    for path in sorted(src_root.rglob("*")):
        rel_repo = path.relative_to(repo_root)
        if should_skip_relative_path(rel_repo):
            continue
        rel_sub = path.relative_to(src_root)
        target = dst_root / rel_sub
        if path.is_dir():
            target.mkdir(parents=True, exist_ok=True)
        elif path.is_file():
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, target)


def download_embeddable_python(python_version: str, cache_dir: Path) -> Path:
    cache_dir.mkdir(parents=True, exist_ok=True)
    archive = cache_dir / f"python-{python_version}-embed-amd64.zip"
    if archive.is_file() and archive.stat().st_size > 0:
        return archive
    url = EMBED_URL_TEMPLATE.format(version=python_version)
    print(f"Downloading {url} ...")
    tmp = archive.with_suffix(".zip.part")
    urllib.request.urlretrieve(url, tmp)
    tmp.replace(archive)
    return archive


def build_frontend(repo_root: Path) -> None:
    frontend_dir = repo_root / "frontend"
    npm = shutil.which("npm.cmd") or shutil.which("npm")
    if not npm:
        raise RuntimeError("npm not found; install Node.js or pass --skip-frontend-build")
    subprocess.run([npm, "ci", "--no-audit", "--no-fund"], cwd=frontend_dir, check=True)
    subprocess.run([npm, "run", "build"], cwd=frontend_dir, check=True)


def install_dependencies(site_packages: Path, dependencies: list[str]) -> None:
    site_packages.mkdir(parents=True, exist_ok=True)
    cmd = [
        sys.executable,
        "-m",
        "pip",
        "install",
        "--no-cache-dir",
        "--upgrade",
        "--target",
        str(site_packages),
        *dependencies,
    ]
    print("Installing dependencies:", ", ".join(dependencies))
    subprocess.run(cmd, check=True)
    # Remove redundant bytecode caches from installed packages to keep ZIP compact.
    for cache_dir in list(site_packages.rglob("__pycache__")):
        if cache_dir.is_dir():
            shutil.rmtree(cache_dir)


def create_zip_archive(bundle_dir: Path, zip_path: Path) -> str:
    """Pack ``bundle_dir`` inside a top-level folder and return its SHA-256 hex."""
    zip_path.parent.mkdir(parents=True, exist_ok=True)
    top_name = bundle_dir.name
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for path in sorted(bundle_dir.rglob("*")):
            if path.is_file():
                arcname = Path(top_name) / path.relative_to(bundle_dir)
                zf.write(path, arcname.as_posix())
    digest = hashlib.sha256()
    with zip_path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def build_portable_bundle(
    repo_root: Path,
    *,
    tag_label: str | None = None,
    python_version: str = DEFAULT_PYTHON_VERSION,
    output_dir: Path | None = None,
    skip_frontend_build: bool = False,
) -> tuple[Path, Path]:
    version, web_deps = read_project_metadata(repo_root / "pyproject.toml")
    label = tag_label or f"v{version}"
    safe_label = re.sub(r"[^A-Za-z0-9._-]+", "-", label).strip("-")
    out_dir = output_dir or (repo_root / "dist")
    bundle_name = f"zzz-calculator-{safe_label}-win-x64"
    stage_root = out_dir / "_stage"
    bundle_dir = stage_root / bundle_name

    if bundle_dir.exists():
        shutil.rmtree(bundle_dir)
    bundle_dir.mkdir(parents=True, exist_ok=True)

    if not skip_frontend_build:
        build_frontend(repo_root)
    dist_dir = repo_root / "frontend" / "dist"
    if not (dist_dir / "index.html").is_file():
        raise RuntimeError(f"Missing prebuilt frontend at {dist_dir / 'index.html'}")

    embed_zip = download_embeddable_python(
        python_version, repo_root / ".cache" / "portable-build"
    )
    runtime_dir = bundle_dir / "runtime"
    runtime_dir.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(embed_zip, "r") as zf:
        zf.extractall(runtime_dir)

    py_parts = python_version.split(".")
    pth_path = runtime_dir / f"python{py_parts[0]}{py_parts[1]}._pth"
    pth_path.write_text(build_pth_content(python_version), encoding="ascii")

    install_dependencies(runtime_dir / "Lib" / "site-packages", web_deps)

    copy_filtered_tree(repo_root / "core", bundle_dir / "core", repo_root)
    copy_filtered_tree(repo_root / "web", bundle_dir / "web", repo_root)
    copy_filtered_tree(dist_dir, bundle_dir / "frontend" / "dist", repo_root)

    shutil.copy2(repo_root / "scripts" / "portable_launcher.py", bundle_dir / "launcher.py")
    shutil.copy2(repo_root / "README.md", bundle_dir / "README.md")
    shutil.copy2(repo_root / "CHANGELOG.md", bundle_dir / "CHANGELOG.md")
    (bundle_dir / "ZZZ-Calculator.bat").write_bytes(build_batch_launcher().encode("utf-8"))
    # UTF-8 BOM ensures legacy Windows Notepad renders Chinese cleanly.
    (bundle_dir / "README-PORTABLE.txt").write_bytes(
        build_portable_readme(label).encode("utf-8-sig")
    )

    zip_path = out_dir / f"{bundle_name}.zip"
    sha256 = create_zip_archive(bundle_dir, zip_path)
    sha_path = out_dir / f"{bundle_name}.zip.sha256"
    sha_path.write_text(f"{sha256}  {zip_path.name}\n", encoding="ascii")
    shutil.rmtree(stage_root, ignore_errors=True)
    print(f"Built {zip_path} ({zip_path.stat().st_size / (1024 * 1024):.1f} MB)")
    print(f"SHA-256: {sha256}")
    return zip_path, sha_path


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build Windows portable ZIP bundle")
    parser.add_argument("--tag", default=None, help="Release tag label (e.g. v3.0)")
    parser.add_argument(
        "--python-version",
        default=DEFAULT_PYTHON_VERSION,
        help=f"Official Python embeddable version (default {DEFAULT_PYTHON_VERSION})",
    )
    parser.add_argument("--output-dir", type=Path, default=None, help="Output directory (default dist/)")
    parser.add_argument(
        "--skip-frontend-build",
        action="store_true",
        help="Reuse existing frontend/dist instead of running npm ci && npm run build",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    repo_root = Path(__file__).resolve().parents[1]
    build_portable_bundle(
        repo_root,
        tag_label=args.tag,
        python_version=args.python_version,
        output_dir=args.output_dir,
        skip_frontend_build=args.skip_frontend_build,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

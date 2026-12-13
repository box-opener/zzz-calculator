from pathlib import Path
import socket
import zipfile

import pytest

from scripts.build_windows_portable import (
    build_batch_launcher,
    build_portable_readme,
    build_pth_content,
    create_zip_archive,
    read_project_metadata,
    should_skip_relative_path,
)
from scripts.portable_launcher import find_free_port, parse_args


def test_read_project_metadata_includes_web_dependencies_and_certifi():
    version, deps = read_project_metadata(Path("pyproject.toml"))
    assert version == "3.0.0"
    assert any(d.startswith("fastapi") for d in deps)
    assert any(d.startswith("uvicorn") for d in deps)
    assert any(d.startswith("genshin") for d in deps)
    assert any(d.startswith("qrcode") for d in deps)
    assert any(d.startswith("certifi") for d in deps)


def test_build_pth_content_enables_site_packages_and_bundle_root():
    content = build_pth_content("3.12.10")
    assert content.splitlines() == [
        "python312.zip",
        ".",
        "Lib/site-packages",
        "..",
        "import site",
    ]
    with pytest.raises(ValueError):
        build_pth_content("bad")


def test_batch_launcher_uses_crlf_utf8_and_embedded_python():
    bat = build_batch_launcher()
    assert "\r\n" in bat
    assert "chcp 65001 >nul" in bat
    assert '"%ROOT%runtime\\python.exe" -X utf8 "%ROOT%launcher.py" %*' in bat


def test_portable_readme_contains_label_and_crlf():
    readme = build_portable_readme("v3.0")
    assert "v3.0" in readme
    assert "ZZZ-Calculator.bat" in readme
    assert "\r\n" in readme


def test_should_skip_relative_path_filters_cache_legacy_and_icloud_duplicates():
    assert should_skip_relative_path(Path("core/__pycache__/x.pyc"))
    assert should_skip_relative_path(Path("core/data/endgame/3.2/manifest.json"))
    assert should_skip_relative_path(Path("core/data/characters/claret 2.json"))
    assert should_skip_relative_path(Path("tests/unit/test_release_agents 2.py"))
    assert not should_skip_relative_path(Path("core/data/endgame/3.4/manifest.json"))
    assert not should_skip_relative_path(Path("core/application/endgame/reviewed-evidence.json"))


def test_create_zip_archive_wraps_single_top_level_folder(tmp_path: Path):
    bundle = tmp_path / "zzz-calculator-v3.0-win-x64"
    (bundle / "runtime").mkdir(parents=True)
    (bundle / "ZZZ-Calculator.bat").write_text("echo ok\r\n", encoding="utf-8")
    (bundle / "runtime" / "python312._pth").write_text("..\n", encoding="ascii")

    zip_path = tmp_path / "out" / "zzz-calculator-v3.0-win-x64.zip"
    sha = create_zip_archive(bundle, zip_path)
    assert len(sha) == 64
    with zipfile.ZipFile(zip_path) as zf:
        names = set(zf.namelist())
    assert names == {
        "zzz-calculator-v3.0-win-x64/ZZZ-Calculator.bat",
        "zzz-calculator-v3.0-win-x64/runtime/python312._pth",
    }


def test_find_free_port_skips_occupied_port():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as occupied:
        occupied.bind(("127.0.0.1", 0))
        occupied.listen(1)
        busy_port = occupied.getsockname()[1]
        chosen = find_free_port(busy_port, attempts=10)
        assert chosen > busy_port


def test_portable_launcher_parse_args():
    args = parse_args(["--port", "9001", "--no-browser"])
    assert args.port == 9001
    assert args.host == "127.0.0.1"
    assert args.no_browser is True
    with pytest.raises(SystemExit):
        parse_args(["--port", "80"])

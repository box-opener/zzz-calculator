"""Portable single-process launcher for the Windows zero-install bundle.

Starts uvicorn directly in-process so closing the console window or pressing
Ctrl+C cleanly terminates the server with no orphaned background process.
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import socket
import sys
import threading
import time
import traceback
import urllib.error
import urllib.request
import webbrowser


_LOOPBACK_OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def _configure_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if callable(reconfigure):
            try:
                reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass


def find_free_port(start_port: int = 8000, attempts: int = 20, host: str = "127.0.0.1") -> int:
    """Return the first bindable TCP port in ``[start_port, start_port + attempts)``."""
    upper = min(start_port + attempts - 1, 65535)
    for port in range(start_port, upper + 1):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            try:
                sock.bind((host, port))
            except OSError:
                continue
            return port
    raise RuntimeError(
        f"端口 {start_port}–{upper} 均被占用，请通过 --port 指定其他端口（例如：ZZZ-Calculator.bat --port 9000）。"
    )


def wait_for_health(url: str, *, timeout: float = 30.0, interval: float = 0.25) -> bool:
    """Poll ``/api/health`` bypassing any system HTTP proxy."""
    health_url = f"{url.rstrip('/')}/api/health"
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        try:
            with _LOOPBACK_OPENER.open(health_url, timeout=1.0) as response:
                if response.status == 200:
                    payload = json.loads(response.read().decode("utf-8"))
                    if (
                        payload.get("status") == "ok"
                        and payload.get("schema_version") == "presentation-v1"
                    ):
                        return True
        except (OSError, urllib.error.URLError, ValueError):
            pass
        time.sleep(interval)
    return False


def _ensure_certifi_env() -> None:
    """Ensure SSL certificate bundle resolves cleanly in embeddable runtimes."""
    if os.environ.get("SSL_CERT_FILE"):
        return
    try:
        import certifi
    except ImportError:
        return
    ca_path = certifi.where()
    if ca_path and Path(ca_path).is_file():
        os.environ.setdefault("SSL_CERT_FILE", ca_path)


def _open_when_ready(url: str, *, open_browser: bool, stop_event: threading.Event) -> None:
    deadline = time.monotonic() + 30.0
    health_url = f"{url.rstrip('/')}/api/health"
    while not stop_event.is_set() and time.monotonic() < deadline:
        try:
            with _LOOPBACK_OPENER.open(health_url, timeout=1.0) as response:
                if response.status == 200:
                    payload = json.loads(response.read().decode("utf-8"))
                    if payload.get("status") == "ok":
                        print()
                        print(f"已启动：{url}", flush=True)
                        print(
                            "使用期间请保持本窗口打开；直接关闭窗口或按 Ctrl+C 即可停止服务。",
                            flush=True,
                        )
                        if open_browser:
                            try:
                                webbrowser.open(url)
                            except Exception:
                                print(f"未能自动打开浏览器，请手动访问：{url}", flush=True)
                        return
        except (OSError, urllib.error.URLError, ValueError):
            pass
        stop_event.wait(0.25)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="ZZZ Calculator 便携版启动器")
    parser.add_argument("--port", type=int, default=8000, help="监听端口（默认 8000，被占用时自动顺延）")
    parser.add_argument("--host", default="127.0.0.1", help="监听地址（默认 127.0.0.1）")
    parser.add_argument("--no-browser", action="store_true", help="启动后不自动打开浏览器")
    args = parser.parse_args(argv)
    if not 1024 <= args.port <= 65535:
        parser.error("--port 必须在 1024–65535 之间")
    return args


def _resolve_root() -> Path:
    here = Path(__file__).resolve().parent
    if (here / "frontend" / "dist" / "index.html").is_file() or (here / "web").is_dir():
        return here
    parent = here.parent
    if (parent / "web").is_dir():
        return parent
    return here


def main(argv: list[str] | None = None) -> int:
    _configure_stdio()
    args = parse_args(argv)
    root = _resolve_root()
    if str(root) not in sys.path:
        sys.path.insert(0, str(root))
    os.chdir(root)
    _ensure_certifi_env()

    dist_index = root / "frontend" / "dist" / "index.html"
    if not dist_index.is_file():
        print("错误：未找到已构建的前端页面 frontend/dist/index.html，请确认已完整解压压缩包。", file=sys.stderr)
        return 1

    try:
        port = find_free_port(args.port, host=args.host)
        if port != args.port:
            print(f"端口 {args.port} 已被占用，自动改用端口 {port}。", flush=True)

        import uvicorn
        from web.api import app

        version = getattr(app, "version", "")
        banner = f"ZZZ Calculator v{version}（Windows 免安装便携版）" if version else "ZZZ Calculator（Windows 免安装便携版）"
        print("=" * 48, flush=True)
        print(f"  {banner}", flush=True)
        print("=" * 48, flush=True)
        print("正在启动本地计算服务，请稍候…", flush=True)

        url = f"http://{args.host}:{port}"
        stop_event = threading.Event()
        watcher = threading.Thread(
            target=_open_when_ready,
            args=(url,),
            kwargs={"open_browser": not args.no_browser, "stop_event": stop_event},
            daemon=True,
        )
        watcher.start()
        try:
            uvicorn.run(
                app,
                host=args.host,
                port=port,
                log_level="warning",
                access_log=False,
            )
        finally:
            stop_event.set()
            watcher.join(timeout=1.0)
        return 0
    except KeyboardInterrupt:
        print("\n服务已停止。", flush=True)
        return 0
    except Exception:
        log_dir = root / "logs"
        log_dir.mkdir(exist_ok=True)
        log_file = log_dir / "launcher-error.log"
        detail = traceback.format_exc()
        log_file.write_text(detail, encoding="utf-8")
        print("\n启动失败：", file=sys.stderr)
        print(detail, file=sys.stderr)
        print(f"错误日志已写入：{log_file}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

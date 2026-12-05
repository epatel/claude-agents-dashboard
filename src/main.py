import argparse
import atexit
import os
import signal
import sys
import socket
import subprocess
from pathlib import Path

from .config import DATA_DIR_NAME, DEFAULT_HOST, DEFAULT_PORT, MAX_PORT_TRIES


def _get_all_descendant_pids(root_pid: int) -> list[int]:
    """Recursively find all descendant PIDs of a process using pgrep."""
    descendants = []
    try:
        result = subprocess.run(
            ["pgrep", "-P", str(root_pid)],
            capture_output=True, text=True, timeout=5,
        )
        for line in result.stdout.strip().splitlines():
            child_pid = int(line.strip())
            descendants.append(child_pid)
            # Recurse into grandchildren
            descendants.extend(_get_all_descendant_pids(child_pid))
    except Exception:
        pass
    return descendants


def _kill_child_processes():
    """Kill all descendant processes (children, grandchildren, etc.) of the current process.

    This is a last-resort cleanup to prevent orphaned Claude agent processes
    when the macOS wrapper (or any parent) terminates the server.
    Uses recursive pgrep to find the entire process tree, since pkill -P
    only kills direct children and misses grandchildren spawned by the SDK.
    """
    import logging
    logger = logging.getLogger(__name__)
    pid = os.getpid()

    descendants = _get_all_descendant_pids(pid)
    if not descendants:
        return

    logger.info(f"Killing {len(descendants)} descendant process(es): {descendants}")

    # Send SIGTERM to all descendants (leaf-first = reversed)
    for dpid in reversed(descendants):
        try:
            os.kill(dpid, signal.SIGTERM)
        except (ProcessLookupError, PermissionError):
            pass

    # Give them a moment to exit, then force-kill stragglers
    import time
    time.sleep(0.5)

    for dpid in reversed(descendants):
        try:
            os.kill(dpid, signal.SIGKILL)
        except (ProcessLookupError, PermissionError):
            pass


def _signal_handler(signum, frame):
    """Handle SIGTERM/SIGINT by killing children then exiting."""
    _kill_child_processes()
    # Re-raise with default handler so uvicorn can also do its cleanup
    signal.signal(signum, signal.SIG_DFL)
    os.kill(os.getpid(), signum)


def find_available_port(host: str = DEFAULT_HOST, start: int = DEFAULT_PORT) -> int:
    for port in range(start, start + MAX_PORT_TRIES):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            try:
                s.bind((host, port))
                return port
            except OSError:
                continue
    raise RuntimeError(f"No available port found in range {start}-{start + MAX_PORT_TRIES}")


def get_project_name(target: Path) -> str:
    try:
        result = subprocess.run(
            ["git", "-C", str(target), "rev-parse", "--show-toplevel"],
            capture_output=True, text=True, check=True,
        )
        return Path(result.stdout.strip()).name
    except subprocess.CalledProcessError:
        return target.name


def _is_git_repo(path: Path) -> bool:
    try:
        subprocess.run(
            ["git", "-C", str(path), "rev-parse", "--git-dir"],
            capture_output=True, check=True,
        )
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        return False


def _discover_subrepos(parent: Path) -> list[str]:
    """Return sorted names of immediate subdirectories of `parent` that are git repos."""
    if not parent.is_dir():
        return []
    return sorted(
        p.name for p in parent.iterdir()
        if p.is_dir() and not p.name.startswith(".") and _is_git_repo(p)
    )


def _parse_args(argv=None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Agents Dashboard — scrum board for Claude agents")
    parser.add_argument("target", nargs="?", default=str(Path.cwd()),
                        help="Path to the target git project (default: current directory)")
    parser.add_argument("--host", default=DEFAULT_HOST,
                        help=f"Host address to bind to (default: {DEFAULT_HOST}). "
                             "Use 0.0.0.0 to accept connections from any network interface.")
    parser.add_argument("--port", type=int, default=None,
                        help=f"Port to bind to (default: auto-detect starting from {DEFAULT_PORT})")
    parser.add_argument("--experimental", action="store_true", default=False,
                        help="Enable experimental features (Ollama, Tiiny and Kimi providers). "
                             "Note: Kimi agents get a weaker worktree boundary than Claude "
                             "agents — the dashboard denies out-of-worktree paths only on the "
                             "tool calls kimi asks permission for, and merely logs the rest. "
                             "See AGENT_FILES/CARDS/KIMI_PROVIDER.md.")
    parser.add_argument("--ui-map", action="store_true", default=False,
                        help="Enable PROJECT_MAP UI overlays (data-map-name discovery + spacing visualizer). "
                             "See AGENT_FILES/CARDS/PROJECT_MAP.md.")
    return parser.parse_args(argv)


def _detect_repos(target_project: Path) -> list[str] | None:
    """None in single-repo mode; the subrepo names in multi-repo mode. Exits if neither.

    single — target is itself a git repo (original behavior)
    multi  — target is a folder containing ≥1 git subdirectory (repos live side-by-side)
    """
    if _is_git_repo(target_project):
        return None
    subrepos = _discover_subrepos(target_project)
    if not subrepos:
        print(
            f"Error: {target_project} is not a git repository and contains no git subdirectories"
        )
        sys.exit(1)
    return subrepos


def _ensure_data_dir_ignored(target_project: Path) -> None:
    """Add agents-lab/ to the target repo's .gitignore and commit that change.

    Single-repo mode only — in multi mode the parent isn't a git repo, and each
    subrepo's git scope doesn't include paths outside itself.
    """
    gitignore = target_project / ".gitignore"
    ignore_entry = DATA_DIR_NAME + "/"
    if not gitignore.exists():
        gitignore.write_text(f"{ignore_entry}\n")
    else:
        content = gitignore.read_text()
        if ignore_entry in content.splitlines():
            return
        with gitignore.open("a") as f:
            if not content.endswith("\n"):
                f.write("\n")
            f.write(f"{ignore_entry}\n")

    subprocess.run(
        ["git", "-C", str(target_project), "add", ".gitignore"],
        capture_output=True,
    )
    subprocess.run(
        ["git", "-C", str(target_project), "commit", "-m", "Add agents-lab/ to .gitignore"],
        capture_output=True,
    )


def _display_host(host: str) -> str:
    """The address to show and call back on (0.0.0.0 binds everywhere; use loopback)."""
    return "127.0.0.1" if host == "0.0.0.0" else host


def _print_banner(args, target_project: Path, repos, port: int) -> None:
    display_host = _display_host(args.host)
    print(f"Agents Dashboard for: {get_project_name(target_project)}")
    print(f"Target project: {target_project}")
    if repos:
        print(f"Multi-repo mode — {len(repos)} repo(s): {', '.join(repos)}")
    print(f"Data directory: {target_project / DATA_DIR_NAME}")
    print(f"Starting on: http://{display_host}:{port}")
    if args.host == "0.0.0.0":
        print(f"⚠️  Accepting connections from all network interfaces")
    if args.experimental:
        print(f"🧪 Experimental features enabled (Ollama + Tiiny + Kimi providers)")
        print("   ⚠️  Kimi agents have a weaker worktree boundary than Claude agents — "
              "see AGENT_FILES/CARDS/KIMI_PROVIDER.md")
    if args.ui_map:
        print(f"🗺  UI map overlays enabled (AGENT_FILES/CARDS/PROJECT_MAP.md)")


_LOG_LEVELS = ("DEBUG", "INFO", "WARNING", "ERROR")


def _log_level() -> str:
    """The LOG_LEVEL environment variable (default INFO), e.g. `LOG_LEVEL=DEBUG ./run.sh`."""
    level = os.environ.get("LOG_LEVEL", "INFO").strip().upper()
    if level not in _LOG_LEVELS:
        print(f"⚠️  Unknown LOG_LEVEL={level!r}; use one of {', '.join(_LOG_LEVELS)}. Using INFO.")
        return "INFO"
    return level


def _configure_logging(level: str) -> None:
    import logging

    # App and library logging at the same level as uvicorn's
    logging.basicConfig(level=level, format="%(levelname)s:     %(name)s - %(message)s")

    # Suppress noisy polling endpoint from access logs
    class _QuietStatsFilter(logging.Filter):
        def filter(self, record):
            return "/api/stats" not in record.getMessage()

    logging.getLogger("uvicorn.access").addFilter(_QuietStatsFilter())


def main():
    args = _parse_args()
    target_project = Path(args.target).resolve()
    host = args.host
    repos = _detect_repos(target_project)

    # Initialize agents-lab directory (lives at target_project root in both modes)
    data_dir = target_project / DATA_DIR_NAME
    data_dir.mkdir(exist_ok=True)
    (data_dir / "assets").mkdir(exist_ok=True)
    if repos is None:
        _ensure_data_dir_ignored(target_project)

    port = args.port if args.port is not None else find_available_port(host)
    display_host = _display_host(host)
    # The dashboard's own base URL, for out-of-process tool proxies (e.g. the
    # Kimi board-tools MCP server) that call back into the HTTP API.
    os.environ["DASHBOARD_BASE_URL"] = f"http://{display_host}:{port}"
    _print_banner(args, target_project, repos, port)

    import uvicorn
    from .web.app import create_app

    log_level = _log_level()
    _configure_logging(log_level)

    # Register cleanup handlers to kill child processes (Claude agents) on exit.
    # This prevents orphaned processes when the macOS wrapper terminates the server.
    signal.signal(signal.SIGTERM, _signal_handler)
    signal.signal(signal.SIGINT, _signal_handler)
    atexit.register(_kill_child_processes)

    app = create_app(target_project, data_dir, experimental=args.experimental, repos=repos, ui_map=args.ui_map)
    uvicorn.run(app, host=host, port=port, log_level=log_level.lower())


if __name__ == "__main__":
    main()

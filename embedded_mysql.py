"""
Embedded MySQL server management.

Handles starting, stopping, and path resolution for the bundled
MariaDB/MySQL instance shipped alongside the application.
"""

import os
import sys
import subprocess
import time
import socket
import atexit
import logging

from config import Config

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
#  Module state
# ---------------------------------------------------------------------------
_mysql_proc = None

# ---------------------------------------------------------------------------
#  Path helpers
# ---------------------------------------------------------------------------

def _app_base_dir() -> str:
    """Return the application root directory (handles PyInstaller frozen mode)."""
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))


def get_mysql_paths() -> dict:
    """
    Resolve all MySQL-related paths.

    Priority:
        1. ``Config.MYSQL_HOME`` (env var / .env)
        2. ``<app_root>/mysql``  (default bundled location)

    Returns dict with keys: ``base``, ``bin``, ``ini``, ``data``, ``log``.
    """
    base = Config.MYSQL_HOME or os.path.join(_app_base_dir(), "mysql")
    base = os.path.abspath(base)

    return {
        "base": base,
        "bin":  os.path.join(base, "bin", "mysqld.exe"),
        "ini":  os.path.join(base, "my.ini"),
        "data": os.path.join(base, "data"),
        "log":  os.path.join(_app_base_dir(), "mysql_start.log"),
    }

# ---------------------------------------------------------------------------
#  Network helpers
# ---------------------------------------------------------------------------

def _is_port_in_use(host: str, port: int) -> bool:
    """Return True if *something* is already listening on ``host:port``."""
    try:
        with socket.create_connection((host, port), timeout=1):
            return True
    except OSError:
        return False


def _wait_for_ready(host: str, port: int, timeout: int = 15) -> bool:
    """Block until MySQL accepts connections or *timeout* seconds elapse."""
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            with socket.create_connection((host, port), timeout=1):
                return True
        except OSError:
            time.sleep(0.3)
    return False

# ---------------------------------------------------------------------------
#  Public API
# ---------------------------------------------------------------------------

def start_mysql() -> None:
    """
    Start the bundled MySQL server (idempotent).

    * Skips if the process is already managed by this module.
    * Skips if the configured port is already in use (external instance).
    * Registers :func:`stop_mysql` via ``atexit`` on first successful start.
    """
    global _mysql_proc
    if _mysql_proc is not None:
        return

    host, port = Config.MYSQL_HOST, Config.MYSQL_PORT

    if _is_port_in_use(host, port):
        logger.info("Port %s already in use — assuming external MySQL.", port)
        return

    paths = get_mysql_paths()

    # Validate critical paths
    if not os.path.exists(paths["bin"]):
        raise RuntimeError(f"mysqld.exe not found at: {paths['bin']}")
    if not os.path.isdir(paths["data"]):
        logger.warning("Data directory missing: %s", paths["data"])

    # Start mysqld
    with open(paths["log"], "a", encoding="utf-8") as log:
        log.write(f"\n=== Starting MySQL (base: {paths['base']}) ===\n")

        _mysql_proc = subprocess.Popen(
            [
                paths["bin"],
                f"--defaults-file={paths['ini']}",
                f"--datadir={paths['data']}",
                f"--port={port}",
            ],
            stdout=log,
            stderr=log,
        )
        log.write(f"PID = {_mysql_proc.pid}\n")

    # Wait for readiness
    if not _wait_for_ready(host, port):
        stop_mysql()
        raise RuntimeError("MySQL did not become ready within timeout")

    atexit.register(stop_mysql)
    logger.info("MySQL started (PID %s) on port %s.", _mysql_proc.pid, port)


def stop_mysql() -> None:
    """Gracefully stop the managed MySQL process (idempotent)."""
    global _mysql_proc
    if _mysql_proc is None:
        return

    logger.info("Stopping MySQL (PID %s)…", _mysql_proc.pid)

    try:
        _mysql_proc.terminate()
        _mysql_proc.wait(timeout=5)
    except Exception:
        try:
            _mysql_proc.kill()
        except Exception:
            pass
    finally:
        _mysql_proc = None

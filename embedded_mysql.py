# embedded_mysql.py
import os
import sys
import subprocess
import time

_mysql_proc = None


def _app_base_dir() -> str:
    if getattr(sys, "frozen", False):
        # running as EXE
        return os.path.dirname(sys.executable)
    # running from source
    return os.path.dirname(os.path.abspath(__file__))


import socket
import time

def _wait_for_mysql(host="127.0.0.1", port=3306, timeout=10):
    start = time.time()
    while time.time() - start < timeout:
        try:
            with socket.create_connection((host, port), timeout=1):
                return True
        except OSError:
            time.sleep(0.2)
    return False


def start_mysql() -> None:
    global _mysql_proc
    if _mysql_proc is not None:
        return

    base_dir = _app_base_dir()
    mysql_dir = os.path.join(base_dir, "mysql")
    bin_path = os.path.join(mysql_dir, "bin", "mysqld.exe")
    my_ini = os.path.join(mysql_dir, "my.ini")
    data_dir = os.path.join(mysql_dir, "data")

    log_path = os.path.join(base_dir, "mysql_start.log")
    with open(log_path, "a", encoding="utf-8") as log:
        log.write("\n=== Starting MySQL ===\n")

        if not os.path.exists(bin_path):
            log.write("ERROR: mysqld.exe not found\n")
            raise RuntimeError(f"mysqld.exe not found at: {bin_path}")

        _mysql_proc = subprocess.Popen(
            [
                bin_path,
                f"--defaults-file={my_ini}",
                f"--datadir={data_dir}",
            ],
            stdout=log,
            stderr=log,
        )

        log.write(f"mysqld PID = {_mysql_proc.pid}\n")
        log.flush()

    # wait ONLY until MySQL is actually ready
    if not _wait_for_mysql():
        raise RuntimeError("MySQL failed to start within timeout")


def stop_mysql() -> None:
    """
    Stop the bundled MySQL server if we started it.
    """
    global _mysql_proc
    if _mysql_proc is None:
        return

    base_dir = _app_base_dir()
    log_path = os.path.join(base_dir, "mysql_start.log")
    with open(log_path, "a", encoding="utf-8") as log:
        log.write("Stopping MySQL\n")

    try:
        _mysql_proc.terminate()
        _mysql_proc.wait(timeout=10)
    except Exception:
        _mysql_proc.kill()
    finally:
        _mysql_proc = None


# if __name__ == "__main__":
    # Test-only: start and stop to see if mysqld runs correctly
    # start_mysql()
    # time.sleep(500)
    # stop_mysql()

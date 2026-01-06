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


def start_mysql() -> None:
    """
    Start bundled MySQL/MariaDB server if not already running.
    Logs everything to mysql_start.log in the app folder.
    """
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
        log.write(f"base_dir   = {base_dir}\n")
        log.write(f"mysql_dir  = {mysql_dir}\n")
        log.write(f"bin_path   = {bin_path}\n")
        log.write(f"my_ini     = {my_ini}\n")
        log.write(f"data_dir   = {data_dir}\n")

        if not os.path.exists(bin_path):
            log.write("ERROR: mysqld.exe not found\n")
            log.flush()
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

    # simple wait; for production you’d poll the port
    time.sleep(5)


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

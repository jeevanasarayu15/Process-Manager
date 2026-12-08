
import psutil
import os
import time

previous_io = {}


def identify_process_type(process):

    try:
        username = process.username()
        exe_path = process.exe()

        system_accounts = [
            "NT AUTHORITY\\SYSTEM",
            "NT AUTHORITY\\LOCAL SERVICE",
            "NT AUTHORITY\\NETWORK SERVICE"
        ]

        if username and username.upper() in [
            account.upper() for account in system_accounts
        ]:
            return "System"

        if exe_path:
            windows_dir = os.environ.get("WINDIR", r"C:\Windows")

            if os.path.normcase(exe_path).startswith(
                os.path.normcase(windows_dir + os.sep)
            ):
                return "System"

        return "User"

    except (psutil.AccessDenied, psutil.NoSuchProcess):
        return "Unknown"


def collect_processes():

    processes = []

    # Initialize CPU measurements and I/O counters
    for p in psutil.process_iter():
        try:
            p.cpu_percent(interval=None)

            io = p.io_counters()

            if io:
                previous_io[p.pid] = (
                    io.read_bytes + io.write_bytes
                )

        except (psutil.NoSuchProcess, psutil.AccessDenied):
            pass

    time.sleep(1)

    for p in psutil.process_iter(['pid', 'name', 'memory_info']):

        try:
            pid = p.info['pid']
            name = p.info['name'] or "Unknown"

            cpu = p.cpu_percent(interval=None)

            memory = p.info['memory_info'].rss / (1024 * 1024)

            io = p.io_counters()

            read_mb = 0
            write_mb = 0
            io_rate = 0

            if io:

                read_mb = io.read_bytes / (1024 * 1024)
                write_mb = io.write_bytes / (1024 * 1024)

                current_total = io.read_bytes + io.write_bytes

                if pid in previous_io:

                    difference = max(
                        0,
                        current_total - previous_io[pid]
                    )

                    io_rate = difference / (1024 * 1024)

                previous_io[pid] = current_total

            process_type = identify_process_type(p)

            processes.append({
                'pid': pid,
                'name': name,
                'cpu': cpu,
                'memory': memory,
                'read_mb': read_mb,
                'write_mb': write_mb,
                'io_rate': io_rate,
                'process_type': process_type
            })

        except (
            psutil.NoSuchProcess,
            psutil.AccessDenied,
            psutil.ZombieProcess
        ):
            pass

    return processes

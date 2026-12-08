
# Classification thresholds

CPU_THRESHOLD = 20.0
IO_THRESHOLD = 1.0


def classify_process(cpu, io_rate):
    """
    Classify a process based on CPU and I/O activity.

    CPU and I/O thresholds are project-defined heuristics.
    """

    if cpu >= CPU_THRESHOLD:
        return "CPU Bound"

    elif cpu < 10 and io_rate >= IO_THRESHOLD:
        return "I/O Bound"

    else:
        return "Low Activity/Other"


from process_monitor import collect_processes
from classifier import classify_process

print("=" * 120)
print("                         PROCESS MANAGER")
print("=" * 120)

processes = collect_processes()

print(
    f"{'PID':<9}"
    f"{'PROCESS NAME':<22}"
    f"{'CPU %':<10}"
    f"{'MEMORY MB':<13}"
    f"{'I/O MB/s':<12}"
    f"{'PROCESS TYPE':<15}"
    f"{'CLASSIFICATION':<22}"
)

print("-" * 120)

for process in processes:

    classification = classify_process(
        process['cpu'],
        process['io_rate']
    )

    print(
        f"{process['pid']:<9}"
        f"{process['name'][:20]:<22}"
        f"{process['cpu']:<10.2f}"
        f"{process['memory']:<13.2f}"
        f"{process['io_rate']:<12.2f}"
        f"{process['process_type']:<15}"
        f"{classification:<22}"
    )

print("-" * 120)
print("Total processes:", len(processes))
print("Monitoring completed.")

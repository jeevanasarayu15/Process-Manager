
import tkinter as tk
from tkinter import ttk
from collections import deque
import psutil

from process_monitor import collect_processes
from classifier import classify_process

import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg


class ProcessManager:

    def __init__(self, root):
        self.root = root
        self.root.title("Process Manager Dashboard")
        self.root.geometry("1250x850")
        self.root.configure(bg="#F1F5F9")

        self.processes = []
        self.after_id = None
        self.cpu_history = deque(maxlen=30)
        self.memory_history = deque(maxlen=30)

        self.create_dashboard()
        self.refresh_data()

    def create_dashboard(self):

        # Main heading
        heading = tk.Label(
            self.root,
            text="PROCESS MANAGER",
            font=("Arial", 24, "bold"),
            bg="#F1F5F9",
            fg="#1E293B"
        )
        heading.pack(pady=15)

        subtitle = tk.Label(
            self.root,
            text="Live System Process Monitoring",
            font=("Arial", 11),
            bg="#F1F5F9",
            fg="#64748B"
        )
        subtitle.pack()

        # Summary cards
        summary = tk.Frame(self.root, bg="#F1F5F9")
        summary.pack(fill="x", padx=20, pady=15)

        self.cpu_label = self.create_card(
            summary, "CPU USAGE", "0%"
        )

        self.memory_label = self.create_card(
            summary, "MEMORY USAGE", "0%"
        )

        self.count_label = self.create_card(
            summary, "TOTAL PROCESSES", "0"
        )

        # Search and refresh
        controls = tk.Frame(self.root, bg="#F1F5F9")
        controls.pack(fill="x", padx=25, pady=10)

        tk.Label(
            controls,
            text="Search Process:",
            bg="#F1F5F9",
            font=("Arial", 11)
        ).pack(side="left")

        self.search_entry = tk.Entry(
            controls,
            width=25,
            font=("Arial", 11)
        )
        self.search_entry.pack(side="left", padx=10)

        self.search_entry.bind(
            "<KeyRelease>",
            lambda event: self.refresh_table()
        )

        tk.Button(
            controls,
            text="Refresh Now",
            command=self.refresh_data,
            bg="#2563EB",
            fg="white",
            font=("Arial", 10, "bold"),
            padx=15,
            relief="flat"
        ).pack(side="right")

        # Process table
        table_frame = tk.Frame(self.root)
        table_frame.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=10
        )

        columns = (
            "PID", "Name", "CPU", "Memory",
            "Read", "Write", "I/O Rate",
            "Type", "Classification"
        )

        self.tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            height=12
        )

        widths = {
            "PID": 65,
            "Name": 145,
            "CPU": 75,
            "Memory": 90,
            "Read": 85,
            "Write": 85,
            "I/O Rate": 85,
            "Type": 90,
            "Classification": 145
        }

        for col in columns:
            self.tree.heading(
                col,
                text=col,
                command=lambda c=col: self.sort_column(c)
            )
            self.tree.column(
                col,
                width=widths[col],
                anchor="center"
            )

        scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.tree.yview
        )

        self.tree.configure(
            yscrollcommand=scrollbar.set
        )

        self.tree.pack(
            side="left",
            fill="both",
            expand=True
        )

        scrollbar.pack(side="right", fill="y")

        # Classification colors
        self.tree.tag_configure(
            "cpu", foreground="#DC2626"
        )
        self.tree.tag_configure(
            "io", foreground="#2563EB"
        )
        self.tree.tag_configure(
            "low", foreground="#64748B"
        )

        # Resource graphs
        graph_title = tk.Label(
            self.root,
            text="SYSTEM RESOURCE USAGE",
            font=("Arial", 13, "bold"),
            bg="#F1F5F9",
            fg="#1E293B"
        )
        graph_title.pack(pady=8)

        self.figure, self.axes = plt.subplots(
            1, 2, figsize=(10, 2.5)
        )

        self.figure.tight_layout(pad=3)

        self.canvas = FigureCanvasTkAgg(
            self.figure,
            master=self.root
        )

        self.canvas.get_tk_widget().pack(
            fill="x",
            padx=20,
            pady=5
        )

        # Status bar
        self.status_label = tk.Label(
            self.root,
            text="Monitoring started",
            bg="#F1F5F9",
            fg="#475569",
            font=("Arial", 10)
        )
        self.status_label.pack(pady=8)

    def create_card(self, parent, title, value):

        card = tk.Frame(
            parent,
            bg="white",
            padx=25,
            pady=12,
            relief="solid",
            bd=1
        )

        card.pack(
            side="left",
            expand=True,
            fill="x",
            padx=8
        )

        tk.Label(
            card,
            text=title,
            font=("Arial", 10, "bold"),
            bg="white",
            fg="#64748B"
        ).pack()

        label = tk.Label(
            card,
            text=value,
            font=("Arial", 21, "bold"),
            bg="white",
            fg="#2563EB"
        )

        label.pack(pady=5)

        return label

    def refresh_data(self):

        # Prevent multiple automatic refresh loops
        if self.after_id is not None:
            self.root.after_cancel(self.after_id)
            self.after_id = None

        try:
            self.status_label.config(
                text="Collecting process information..."
            )

            self.root.update_idletasks()

            self.processes = collect_processes()

            # Overall CPU and memory usage
            cpu = psutil.cpu_percent(interval=None)
            memory = psutil.virtual_memory().percent

            self.cpu_label.config(text=f"{cpu:.1f}%")
            self.memory_label.config(text=f"{memory:.1f}%")
            self.count_label.config(
                text=str(len(self.processes))
            )

            # Store graph data
            self.cpu_history.append(cpu)
            self.memory_history.append(memory)

            self.refresh_table()
            self.update_graphs()

            self.status_label.config(
                text="Monitoring Active | Auto refresh: 3 seconds"
            )

        except Exception as error:
            self.status_label.config(
                text=f"Error: {error}"
            )

        self.after_id = self.root.after(
            3000, self.refresh_data
        )

    def refresh_table(self):

        for item in self.tree.get_children():
            self.tree.delete(item)

        search = self.search_entry.get().lower()

        for process in self.processes:

            name = process['name']

            if search not in name.lower():
                continue

            classification = classify_process(
                process['cpu'],
                process['io_rate']
            )

            if classification == "CPU Bound":
                tag = "cpu"
            elif classification == "I/O Bound":
                tag = "io"
            else:
                tag = "low"

            self.tree.insert(
                "",
                "end",
                values=(
                    process['pid'],
                    name,
                    f"{process['cpu']:.2f}%",
                    f"{process['memory']:.2f} MB",
                    f"{process['read_mb']:.2f} MB",
                    f"{process['write_mb']:.2f} MB",
                    f"{process['io_rate']:.2f} MB/s",
                    process['process_type'],
                    classification
                ),
                tags=(tag,)
            )

    def sort_column(self, column):

        items = list(self.tree.get_children())
        columns = self.tree["columns"]
        index = columns.index(column)

        # Toggle sorting order
        reverse = getattr(
            self, "sort_reverse", {}
        ).get(column, False)

        def sort_value(item):
            value = self.tree.item(item, "values")[index]

            try:
                return float(
                    str(value).replace("%", "")
                    .replace(" MB/s", "")
                    .replace(" MB", "")
                )
            except ValueError:
                return str(value).lower()

        items.sort(
            key=sort_value,
            reverse=reverse
        )

        for position, item in enumerate(items):
            self.tree.move(item, "", position)

        if not hasattr(self, "sort_reverse"):
            self.sort_reverse = {}

        self.sort_reverse[column] = not reverse

    def update_graphs(self):

        self.axes[0].clear()
        self.axes[1].clear()

        self.axes[0].plot(
            list(self.cpu_history),
            marker="o"
        )
        self.axes[0].set_title("CPU Usage (%)")
        self.axes[0].set_ylim(0, 100)
        self.axes[0].grid(True)

        self.axes[1].plot(
            list(self.memory_history),
            marker="o"
        )
        self.axes[1].set_title("Memory Usage (%)")
        self.axes[1].set_ylim(0, 100)
        self.axes[1].grid(True)

        self.figure.tight_layout()
        self.canvas.draw_idle()


if __name__ == "__main__":

    root = tk.Tk()
    app = ProcessManager(root)
    root.mainloop()

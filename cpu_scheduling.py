"""
CPU Scheduling Simulator
========================
Simulates two non-preemptive and two preemptive CPU scheduling algorithms:

    Non-preemptive:
        1. First Come First Serve (FCFS)
        2. Shortest Job First (SJF)
    Preemptive:
        3. Round Robin (RR)
        4. Shortest Remaining Time First (SRTF / Preemptive SJF)

Input  (console): number of processes, arrival time and burst time of each
                  process, and the time quantum (Round Robin only).
Output          : Gantt chart, per-process table, average waiting time and
                  average turnaround time.

Formulas used:
    Turnaround Time (TAT) = Completion Time (CT) - Arrival Time (AT)
    Waiting Time    (WT)  = Turnaround Time (TAT) - Burst Time (BT)
"""

import sys
from collections import deque

# When input is piped from a file (python cpu_scheduling.py < input.txt),
# the typed values are not shown on screen. We echo them so the saved
# output reads like a real console session.
ECHO_INPUT = not sys.stdin.isatty()


# ---------------------------------------------------------------------------
# Input helpers
# ---------------------------------------------------------------------------
def read_int(prompt, min_value=0):
    """Keep asking until the user enters a whole number >= min_value."""
    while True:
        raw = input(prompt).strip()
        if ECHO_INPUT:
            print(raw)
        try:
            value = int(raw)
        except ValueError:
            print("  Invalid input. Please enter a whole number.")
            continue
        if value < min_value:
            print(f"  Please enter a number greater than or equal to {min_value}.")
            continue
        return value


def read_processes():
    """Ask for the number of processes and each one's arrival and burst time."""
    n = read_int("Enter number of processes: ", min_value=1)
    processes = []
    for i in range(n):
        print(f"\nProcess P{i + 1}")
        arrival = read_int("  Arrival time: ", min_value=0)
        burst = read_int("  Burst time  : ", min_value=1)  # a process needs at least 1 unit
        processes.append({"pid": i, "name": f"P{i + 1}", "arrival": arrival, "burst": burst})
    return processes


# ---------------------------------------------------------------------------
# Gantt chart helpers
# ---------------------------------------------------------------------------
def add_segment(timeline, name, start, end, merge=True):
    """
    Append an execution block (name, start, end) to the timeline.
    If the same process keeps running back-to-back, the blocks are merged
    so the chart shows one longer block instead of many 1-unit blocks.
    """
    if merge and timeline and timeline[-1][0] == name and timeline[-1][2] == start:
        timeline[-1] = (name, timeline[-1][1], end)
    else:
        timeline.append((name, start, end))


def print_gantt(timeline):
    """
    Draw the Gantt chart, e.g.

        +------+------+------+
        |  P1  |  P2  |  P3  |
        +------+------+------+
        0      5      8      16
    """
    widths = [max(6, len(name) + 4) for name, _, _ in timeline]

    border = "+" + "+".join("-" * w for w in widths) + "+"
    labels = "|" + "|".join(name.center(w) for (name, _, _), w in zip(timeline, widths)) + "|"

    # Time markers are placed directly under each '+' of the border.
    times = str(timeline[0][1])
    cursor = 0
    for (_, _, end), w in zip(timeline, widths):
        cursor += w + 1
        if len(times) >= cursor:      # avoid two numbers touching
            times += " "
        times = times.ljust(cursor) + str(end)

    print("\nGantt Chart:")
    print(border)
    print(labels)
    print(border)
    print(times)


# ---------------------------------------------------------------------------
# Scheduling algorithms
# Each function returns:
#   timeline   -> list of (name, start, end) blocks for the Gantt chart
#   completion -> dict {pid: completion time}
# ---------------------------------------------------------------------------
def fcfs(processes):
    """First Come First Serve: run processes in order of arrival, no preemption."""
    order = sorted(processes, key=lambda p: (p["arrival"], p["pid"]))
    time, timeline, completion = 0, [], {}

    for p in order:
        # CPU sits idle if the next process has not arrived yet
        if time < p["arrival"]:
            add_segment(timeline, "Idle", time, p["arrival"])
            time = p["arrival"]
        add_segment(timeline, p["name"], time, time + p["burst"], merge=False)
        time += p["burst"]
        completion[p["pid"]] = time
    return timeline, completion


def sjf_non_preemptive(processes):
    """
    Non-preemptive Shortest Job First: whenever the CPU becomes free, pick the
    arrived process with the smallest burst time and let it run to completion.
    Ties are broken by earlier arrival, then by process number.
    """
    remaining = list(processes)
    time, timeline, completion = 0, [], {}

    while remaining:
        ready = [p for p in remaining if p["arrival"] <= time]
        if not ready:
            # Nothing has arrived yet: jump ahead to the next arrival
            next_arrival = min(p["arrival"] for p in remaining)
            add_segment(timeline, "Idle", time, next_arrival)
            time = next_arrival
            continue

        p = min(ready, key=lambda q: (q["burst"], q["arrival"], q["pid"]))
        add_segment(timeline, p["name"], time, time + p["burst"], merge=False)
        time += p["burst"]
        completion[p["pid"]] = time
        remaining.remove(p)
    return timeline, completion


def round_robin(processes, quantum):
    """
    Round Robin: processes take turns in a FIFO ready queue. Each one runs for
    at most `quantum` time units; if it still has work left it goes to the back
    of the queue. Processes that arrive while another is running are queued
    BEFORE the preempted process is put back (the usual textbook convention).
    """
    order = sorted(processes, key=lambda p: (p["arrival"], p["pid"]))
    remaining = {p["pid"]: p["burst"] for p in processes}
    queue = deque()
    time, idx, n = 0, 0, len(order)   # idx = next process in `order` not yet queued
    timeline, completion = [], {}

    def enqueue_arrivals(current_time):
        nonlocal idx
        while idx < n and order[idx]["arrival"] <= current_time:
            queue.append(order[idx])
            idx += 1

    while len(completion) < n:
        enqueue_arrivals(time)

        if not queue:
            # Ready queue empty: CPU idles until the next arrival
            next_arrival = order[idx]["arrival"]
            add_segment(timeline, "Idle", time, next_arrival)
            time = next_arrival
            continue

        p = queue.popleft()
        run = min(quantum, remaining[p["pid"]])
        # merge=False so every time slice is shown as its own block
        add_segment(timeline, p["name"], time, time + run, merge=False)
        time += run
        remaining[p["pid"]] -= run

        enqueue_arrivals(time)          # new arrivals go in first...
        if remaining[p["pid"]] > 0:
            queue.append(p)             # ...then the preempted process
        else:
            completion[p["pid"]] = time
    return timeline, completion


def srtf(processes):
    """
    Shortest Remaining Time First (preemptive SJF): simulated one time unit at
    a time. At every unit the arrived process with the least remaining burst
    time gets the CPU, so a newly arrived shorter job preempts the current one.
    """
    remaining = {p["pid"]: p["burst"] for p in processes}
    time, timeline, completion = 0, [], {}

    while len(completion) < len(processes):
        ready = [p for p in processes if p["arrival"] <= time and remaining[p["pid"]] > 0]
        if not ready:
            next_arrival = min(p["arrival"] for p in processes if remaining[p["pid"]] > 0)
            add_segment(timeline, "Idle", time, next_arrival)
            time = next_arrival
            continue

        p = min(ready, key=lambda q: (remaining[q["pid"]], q["arrival"], q["pid"]))
        add_segment(timeline, p["name"], time, time + 1)   # run for 1 unit
        time += 1
        remaining[p["pid"]] -= 1
        if remaining[p["pid"]] == 0:
            completion[p["pid"]] = time
    return timeline, completion


# ---------------------------------------------------------------------------
# Results
# ---------------------------------------------------------------------------
def show_results(title, processes, timeline, completion):
    """Print the Gantt chart, the per-process table and the averages."""
    print("\n" + "=" * 60)
    print(title)
    print("=" * 60)
    print_gantt(timeline)

    print(f"\n{'Process':<8}{'AT':>5}{'BT':>5}{'CT':>6}{'TAT':>6}{'WT':>6}")
    total_tat = total_wt = 0
    for p in processes:
        ct = completion[p["pid"]]
        tat = ct - p["arrival"]       # Turnaround = Completion - Arrival
        wt = tat - p["burst"]         # Waiting    = Turnaround - Burst
        total_tat += tat
        total_wt += wt
        print(f"{p['name']:<8}{p['arrival']:>5}{p['burst']:>5}{ct:>6}{tat:>6}{wt:>6}")

    n = len(processes)
    print(f"\nAverage Waiting Time    : {total_wt / n:.2f}")
    print(f"Average Turnaround Time : {total_tat / n:.2f}")


def main():
    print("CPU SCHEDULING SIMULATOR")
    print("-" * 60)
    processes = read_processes()

    print("\nChoose a scheduling algorithm:")
    print("  1. First Come First Serve (FCFS)       [Non-preemptive]")
    print("  2. Shortest Job First (SJF)            [Non-preemptive]")
    print("  3. Round Robin (RR)                    [Preemptive]")
    print("  4. Shortest Remaining Time First (SRTF)[Preemptive]")
    print("  5. Run all of the above")
    choice = read_int("Enter choice (1-5): ", min_value=1)
    while choice > 5:
        print("  Please choose between 1 and 5.")
        choice = read_int("Enter choice (1-5): ", min_value=1)

    # The time quantum is only needed for Round Robin
    quantum = None
    if choice in (3, 5):
        quantum = read_int("Enter time quantum for Round Robin: ", min_value=1)

    if choice in (1, 5):
        show_results("FIRST COME FIRST SERVE (Non-preemptive)", processes, *fcfs(processes))
    if choice in (2, 5):
        show_results("SHORTEST JOB FIRST (Non-preemptive)", processes, *sjf_non_preemptive(processes))
    if choice in (3, 5):
        show_results(f"ROUND ROBIN (Preemptive, Quantum = {quantum})", processes,
                     *round_robin(processes, quantum))
    if choice in (4, 5):
        show_results("SHORTEST REMAINING TIME FIRST (Preemptive)", processes, *srtf(processes))


if __name__ == "__main__":
    main()

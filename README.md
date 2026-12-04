# CPU Scheduling & Banker's Algorithm Simulator

Python console programs for the OS activity on CPU scheduling and deadlock avoidance.

**Source code:** [PASTE_YOUR_LINK_HERE](https://github.com/Secretus1204/CS19-Second-Laboratory-Exam)

## Requirements
- Python 3.7 or newer (no extra libraries needed)

## Files
| File | Description |
|---|---|
| `cpu_scheduling.py` | CPU scheduling simulator: FCFS and SJF (non-preemptive), Round Robin and SRTF (preemptive) |
| `bankers_algorithm.py` | Banker's Algorithm safety check |
| `samples/scheduling_sample_input.txt` | Sample input for the scheduling program |
| `samples/scheduling_sample_output.txt` | Output of the scheduling program for that input (all 4 algorithms) |
| `samples/bankers_sample_output.txt` | Output of the Banker's program |

## How to run

Open a terminal in this folder.

### 1. CPU Scheduling
```
python cpu_scheduling.py
```
(If `python` is not recognized on Windows, use `py` instead; on macOS/Linux use `python3`.)

You will be asked for:
1. Number of processes
2. Arrival time and burst time of each process
3. The algorithm to run (1 = FCFS, 2 = SJF, 3 = Round Robin, 4 = SRTF, 5 = all)
4. Time quantum (only asked when Round Robin is selected)

The program prints the Gantt chart, a table of completion, turnaround and waiting
times for each process, and the Average Waiting Time and Average Turnaround Time.

To reproduce the sample output using the sample input file:
```
python cpu_scheduling.py < samples/scheduling_sample_input.txt
```

### 2. Banker's Algorithm
```
python bankers_algorithm.py
```
You will be asked for:
1. Number of processes
2. Number of resource types
3. Allocation matrix (one row per process, values separated by spaces, e.g. `0 1 0`)
4. Maximum matrix (same format)
5. Available resources (e.g. `3 3 2`)

The program prints the Need matrix, whether the system is in a **Safe** or
**Unsafe** state, and the **Safe Sequence** if one exists.

## Formulas
- Turnaround Time = Completion Time − Arrival Time
- Waiting Time = Turnaround Time − Burst Time
- Need = Maximum − Allocation (Banker's)

## Notes
- Ties in SJF/SRTF are broken by earlier arrival time, then by lower process number.
- In Round Robin, processes that arrive during a time slice are added to the ready
  queue before the preempted process is put back at the end.
- If the CPU has nothing to run, the Gantt chart shows an `Idle` block.

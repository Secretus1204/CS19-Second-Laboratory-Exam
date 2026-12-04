"""
Banker's Algorithm (Deadlock Avoidance)
=======================================
Checks whether a system is in a SAFE or UNSAFE state.

Input  (console): number of processes, number of resource types,
                  Allocation matrix, Maximum matrix, Available vector.
Output          : Need matrix, safe/unsafe verdict, and the safe sequence.

How it works (Safety Algorithm):
    1. Need[i][j] = Max[i][j] - Allocation[i][j]
       (how many more of resource j process i may still request)
    2. Work = Available, Finish[i] = False for every process.
    3. Find a process i with Finish[i] == False and Need[i] <= Work.
       Pretend it runs to completion and releases its resources:
           Work = Work + Allocation[i],  Finish[i] = True
       Add i to the safe sequence.
    4. Repeat step 3 until no such process can be found.
    5. If every Finish[i] is True the system is SAFE, otherwise UNSAFE.
"""

import sys

# Print the arrow symbol correctly even on older Windows consoles
try:
    sys.stdout.reconfigure(encoding="utf-8")
except (AttributeError, ValueError):
    pass


# Echo values when input is piped from a file so the output reads naturally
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


def read_row(prompt, length):
    """Read `length` non-negative integers separated by spaces, e.g. '3 3 2'."""
    while True:
        raw = input(prompt).strip()
        if ECHO_INPUT:
            print(raw)
        try:
            values = [int(x) for x in raw.split()]
        except ValueError:
            print("  Invalid input. Use whole numbers separated by spaces.")
            continue
        if len(values) != length:
            print(f"  Please enter exactly {length} values.")
            continue
        if any(v < 0 for v in values):
            print("  Values cannot be negative.")
            continue
        return values


# ---------------------------------------------------------------------------
# Banker's safety algorithm
# ---------------------------------------------------------------------------
def compute_need(allocation, maximum):
    """Need = Max - Allocation, row by row."""
    return [[mx - al for mx, al in zip(max_row, alloc_row)]
            for max_row, alloc_row in zip(maximum, allocation)]


def safety_check(allocation, need, available):
    """
    Run the safety algorithm.
    Returns (is_safe, safe_sequence).
    """
    n = len(allocation)
    work = available[:]          # resources currently free (copy, don't modify input)
    finish = [False] * n
    sequence = []

    while len(sequence) < n:
        progress = False
        # Scan processes in order P0, P1, ... and grant any that can finish
        for i in range(n):
            if not finish[i] and all(need[i][j] <= work[j] for j in range(len(work))):
                # Process i finishes and releases everything it was holding
                work = [work[j] + allocation[i][j] for j in range(len(work))]
                finish[i] = True
                sequence.append(i)
                progress = True
        if not progress:
            break                # no remaining process can be satisfied

    return len(sequence) == n, sequence


def main():
    print("BANKER'S ALGORITHM - SAFE STATE CHECKER")
    print("-" * 60)
    n = read_int("Enter number of processes: ", min_value=1)
    m = read_int("Enter number of resource types: ", min_value=1)

    print(f"\nEnter the Allocation matrix ({m} values per process, separated by spaces):")
    allocation = [read_row(f"  P{i}: ", m) for i in range(n)]

    print(f"\nEnter the Maximum matrix ({m} values per process, separated by spaces):")
    maximum = []
    for i in range(n):
        while True:
            row = read_row(f"  P{i}: ", m)
            # A process can never hold more than its declared maximum
            if all(mx >= al for mx, al in zip(row, allocation[i])):
                maximum.append(row)
                break
            print(f"  Max cannot be less than Allocation {allocation[i]}. Try again.")

    available = read_row(f"\nEnter Available resources ({m} values): ", m)

    # Need = Max - Allocation
    need = compute_need(allocation, maximum)

    print("\nNeed Matrix:")
    for i, row in enumerate(need):
        print(f"P{i}: {row}")

    is_safe, sequence = safety_check(allocation, need, available)

    if is_safe:
        print("\nSystem is in a Safe State.")
        print("Safe Sequence: " + " → ".join(f"P{i}" for i in sequence))
    else:
        print("\nSystem is in an Unsafe State.")
        print("No safe sequence exists.")


if __name__ == "__main__":
    main()

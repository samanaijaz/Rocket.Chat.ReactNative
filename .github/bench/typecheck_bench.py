#!/usr/bin/env python3
"""Type-check benchmark for CI: python3 typecheck_bench.py <runs> <warmups> <name>=<command> ...

Prints a Markdown table of median wall time, CPU time (user+sys, children included) and peak RSS.
"""
import os
import shlex
import statistics
import subprocess
import sys
import time

runs, warmups = int(sys.argv[1]), int(sys.argv[2])
variants = [argument.split("=", 1) for argument in sys.argv[3:]]
rss_divisor = 1024 * 1024 if sys.platform == "darwin" else 1024


def run_once(argv):
    start = time.perf_counter()
    process = subprocess.Popen(argv, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    _, status, usage = os.wait4(process.pid, 0)
    return time.perf_counter() - start, usage.ru_utime + usage.ru_stime, usage.ru_maxrss / rss_divisor, os.waitstatus_to_exitcode(status)


print(f"nproc={os.cpu_count()} runs={runs} warmups={warmups}\n")
print("| Variant | Wall median (s) | Wall stdev | Wall min | CPU median (s) | Peak RSS median (MB) | Exit |")
print("|---|---|---|---|---|---|---|")
for name, command in variants:
    argv = shlex.split(command)
    for _ in range(warmups):
        run_once(argv)
    samples = [run_once(argv) for _ in range(runs)]
    walls, cpus, rss, exits = zip(*samples)
    print(
        f"| {name} | {statistics.median(walls):.3f} | {statistics.stdev(walls):.3f} | {min(walls):.3f}"
        f" | {statistics.median(cpus):.2f} | {statistics.median(rss):.0f} | {sorted(set(exits))} |",
        flush=True,
    )

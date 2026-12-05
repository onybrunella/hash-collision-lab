"""Experiment 3 - Speed of each hash function (Split 3)

Hashes messages of several sizes with MD5, SHA-1, SHA-256 and SHA3-256,
timed with time.perf_counter(), and saves the results in results/exp3_speed.csv.

Usage (from the root of the repository):
    python src/exp3_benchmark.py
    python src/exp3_benchmark.py --repeats 5 --no-large     # quick run, skips 100 MB
"""

import argparse
import csv
import hashlib
import os
import platform
import random
import statistics
import time

HASH_FUNCTIONS = ["md5", "sha1", "sha256", "sha3_256"]

# message size in bytes -> label
# 16 B is the message size used in Experiment 1 (os.urandom(16) / randbytes(16)),
# the other four are the sizes asked in the work split.
SIZES = {
    16: "16 B",
    64: "64 B",
    1024: "1 KB",
    1024 ** 2: "1 MB",
    100 * 1024 ** 2: "100 MB",
}

REPEATS = 10                # timed repetitions per (function, size)
MIN_BATCH_SECONDS = 0.2     # small messages are hashed in a batch that lasts at least this long
OUTPUT = "results/exp3_speed.csv"
SEED = 2026


def calls_per_batch(hash_name, msg):
    """Number of hashes to group in one timed batch so that the batch is long
    enough for perf_counter to measure it precisely (one call for big messages)."""
    calls = 1
    while True:
        start = time.perf_counter()
        for _ in range(calls):
            hashlib.new(hash_name, msg).digest()
        if time.perf_counter() - start >= MIN_BATCH_SECONDS:
            return calls
        calls *= 2


def time_one_repeat(hash_name, msg, calls):
    """Time `calls` hashes of `msg`. Returns seconds per hash."""
    start = time.perf_counter()
    for _ in range(calls):
        hashlib.new(hash_name, msg).digest()
    return (time.perf_counter() - start) / calls


def benchmark(hash_name, size, repeats):
    """Return the list of measured seconds-per-hash for one (function, size)."""
    msg = random_bytes(size)
    calls = calls_per_batch(hash_name, msg)          # also serves as warm-up
    return [time_one_repeat(hash_name, msg, calls) for _ in range(repeats)], calls


def random_bytes(size):
    """Reproducible pseudo-random message (content does not change the speed)."""
    return random.Random(SEED).randbytes(size)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--repeats", type=int, default=REPEATS)
    parser.add_argument("--no-large", action="store_true", help="skip the 100 MB message")
    parser.add_argument("--out", default=OUTPUT)
    args = parser.parse_args()

    sizes = {s: l for s, l in SIZES.items() if not (args.no_large and s >= 100 * 1024 ** 2)}
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    machine = f"{platform.processor() or platform.machine()} | Python {platform.python_version()}"
    print(f"Machine: {machine}\n")

    with open(args.out, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["function", "size_bytes", "size_label", "repeat", "calls",
                         "seconds_per_hash", "hashes_per_second", "mb_per_second"])

        for size, label in sizes.items():
            for name in HASH_FUNCTIONS:
                times, calls = benchmark(name, size, args.repeats)
                for i, t in enumerate(times, start=1):
                    writer.writerow([name, size, label, i, calls, t, 1 / t, size / t / 1e6])
                med = statistics.median(times)
                print(f"{label:>7}  {name:9}  {1 / med:>14,.0f} hashes/s  {size / med / 1e6:>9.1f} MB/s")

    print(f"\nCSV saved in {args.out}")


if __name__ == "__main__":
    main()

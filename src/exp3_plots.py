"""Experiment 3 - Graphs comparing the measurements with the theory (Split 3)

Reads the CSV files of Experiments 1, 2 and 3 and draws four figures in figures/:
  fig1_birthday_attempts.png    mean attempts vs 1.25 * 2^(n/2)          (Split 1 data)
  fig2_success_probability.png  measured P(collision) vs 1 - e^(-k^2/2N) (Split 1 data)
  fig3_speed.png                speed per function and message size     (Split 3 data)
  fig4_security_gap.png         generic attack vs best known attack     (Splits 2 + 3)
and writes the extrapolation table to results/exp3_extrapolation.csv.

Usage (from the root of the repository, after exp3_benchmark.py):
    python src/exp3_plots.py
"""

import csv
import math
import os
import statistics
from collections import defaultdict

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HASH_FUNCTIONS = ["md5", "sha1", "sha256", "sha3_256"]
LABELS = {"md5": "MD5", "sha1": "SHA-1", "sha256": "SHA-256", "sha3_256": "SHA3-256"}
COLORS = {"md5": "#257de0", "sha1": "#f47230", "sha256": "#00b894", "sha3_256": "#f2a600"}
MARKERS = {"md5": "o", "sha1": "s", "sha256": "^", "sha3_256": "D"}
DIGEST_BITS = {"md5": 128, "sha1": 160, "sha256": 256, "sha3_256": 256}
TEXT, TEXT2, GRID = "#191919", "#666666", "#e6e6e6"

EXP1_FILES = ["results/exp1_birthday.csv", "results/exp1_birthday_large.csv"]
EXP3_FILE = "results/exp3_speed.csv"
EXTRA_FILE = "results/exp3_extrapolation.csv"
FIG_DIR = "figures"

N_FOR_PROBABILITY = 32        # value of n used for Figure 2 (100 trials per function)
SPEED_SIZE_FOR_ATTACK = 64    # message size (bytes) whose hashes/s is used for the extrapolation

# Best known collision attack on the full function (Part 1 report, README table).
#   MD5: measured with fastcoll by Split 2 (docs/split2.md, 10 runs, Intel Core Ultra 7 256V)
#   SHA-1: about 2^61.2 SHA-1 computations (Leurent and Peyrin, 2020)
FASTCOLL_SECONDS = [1.50, 8.01, 0.73, 7.11, 3.68, 2.83, 0.83, 1.89, 0.26, 1.20]
SHA1_ATTACK_LOG2 = 61.2

SECONDS_PER_YEAR = 365.25 * 24 * 3600
AGE_OF_UNIVERSE_S = 13.8e9 * SECONDS_PER_YEAR


# ---------------------------------------------------------------- theory

def expected_attempts(n_bits):
    """Mean number of tries before the first collision: sqrt(pi * 2^n / 2) ~ 1.25 * 2^(n/2)."""
    return math.sqrt(math.pi * 2 ** n_bits / 2)


def collision_probability(k, n_bits):
    """P(at least one collision after k tries) ~ 1 - e^(-k^2 / 2N), N = 2^n."""
    return 1 - np.exp(-np.asarray(k, dtype=float) ** 2 / (2 * 2 ** n_bits))


# ---------------------------------------------------------------- data

def read_exp1():
    """attempts[function][n] = list of attempts, from every Experiment 1 CSV found."""
    attempts = defaultdict(lambda: defaultdict(list))
    for path in EXP1_FILES:
        if not os.path.exists(path):
            continue
        with open(path) as f:
            for row in csv.DictReader(f):
                attempts[row["function"]][int(row["n"])].append(int(row["attempts"]))
    return attempts


def read_speed():
    """speed[function][size_bytes] = (median MB/s, median hashes/s, label)."""
    raw = defaultdict(lambda: defaultdict(list))
    labels = {}
    with open(EXP3_FILE) as f:
        for row in csv.DictReader(f):
            size = int(row["size_bytes"])
            raw[row["function"]][size].append((float(row["mb_per_second"]), float(row["hashes_per_second"])))
            labels[size] = row["size_label"]
    speed = defaultdict(dict)
    for name, by_size in raw.items():
        for size, values in by_size.items():
            speed[name][size] = (statistics.median(v[0] for v in values),
                                 statistics.median(v[1] for v in values), labels[size])
    return speed


# ---------------------------------------------------------------- style

def style(ax):
    ax.set_facecolor("white")
    ax.grid(True, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color("#bbbbbb")
    ax.tick_params(colors=TEXT2, labelsize=9)
    ax.xaxis.label.set_color(TEXT)
    ax.yaxis.label.set_color(TEXT)


def save(fig, name):
    os.makedirs(FIG_DIR, exist_ok=True)
    path = os.path.join(FIG_DIR, name)
    fig.savefig(path, dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"saved {path}")


def human_time(seconds):
    if seconds < 60:
        return f"{seconds:.2g} s"
    if seconds < 3600:
        return f"{seconds / 60:.2g} min"
    if seconds < 86400:
        return f"{seconds / 3600:.2g} h"
    years = seconds / SECONDS_PER_YEAR
    if years < 1:
        return f"{seconds / 86400:.2g} days"
    if years < 1e4:
        return f"{years:,.0f} years"
    exponent = math.floor(math.log10(years))
    return f"{years / 10 ** exponent:.1f} × 10^{exponent} years"


# ---------------------------------------------------------------- figure 1

def fig1_attempts(attempts):
    fig, (ax, ax_r) = plt.subplots(2, 1, figsize=(7.5, 6.8), sharex=True,
                                   gridspec_kw={"height_ratios": [3, 1.3], "hspace": 0.08})
    all_n = sorted({n for name in attempts for n in attempts[name]})
    n_line = np.linspace(min(all_n) - 1, max(all_n) + 1, 200)
    ax.plot(n_line, [expected_attempts(n) for n in n_line], color=TEXT2, linewidth=2,
            linestyle="--", label=r"Theory  $\sqrt{\pi N/2}\approx 1.25\cdot 2^{n/2}$", zorder=1)

    offsets = dict(zip(HASH_FUNCTIONS, (-0.45, -0.15, 0.15, 0.45)))  # avoid overlapping markers
    for name in HASH_FUNCTIONS:
        ns = sorted(attempts[name])
        means = np.array([statistics.mean(attempts[name][n]) for n in ns])
        # 95% confidence interval of the mean
        ci = np.array([1.96 * statistics.stdev(attempts[name][n]) / math.sqrt(len(attempts[name][n])) for n in ns])
        theory = np.array([expected_attempts(n) for n in ns])
        x = np.array(ns) + offsets[name]
        kw = dict(color=COLORS[name], marker=MARKERS[name], markersize=6, linewidth=0,
                  elinewidth=1.4, capsize=3, markeredgecolor="white", markeredgewidth=1, zorder=3)
        ax.errorbar(x, means, yerr=ci, label=LABELS[name], **kw)
        ax_r.errorbar(x, means / theory, yerr=ci / theory, **kw)

    ax.set_yscale("log", base=2)
    ax.set_ylabel("Mean attempts before a collision (log scale)")
    ax.set_title("Experiment 1: birthday attack on truncated hashes vs theory",
                 color=TEXT, fontsize=12, loc="left", pad=10)
    ax.legend(frameon=False, fontsize=9, loc="upper left")
    style(ax)

    ax_r.axhline(1, color=TEXT2, linestyle="--", linewidth=1.5)
    ax_r.set_ylabel("Measured / theory")
    ax_r.set_xlabel("Number of bits kept, n")
    ax_r.set_xticks(all_n)
    ax_r.set_ylim(0.6, 1.4)
    style(ax_r)
    ax_r.text(0.99, 0.06, "error bars: 95% confidence interval of the mean",
              transform=ax_r.transAxes, ha="right", fontsize=8, color=TEXT2)
    save(fig, "fig1_birthday_attempts.png")


# ---------------------------------------------------------------- figure 2

def fig2_probability(attempts, n_bits=N_FOR_PROBABILITY):
    fig, ax = plt.subplots(figsize=(7.5, 4.6))
    k_max = max(max(attempts[name][n_bits]) for name in HASH_FUNCTIONS)
    k = np.linspace(0, k_max * 1.05, 400)
    ax.plot(k, collision_probability(k, n_bits), color=TEXT2, linewidth=2.5, linestyle="--",
            label=r"Theory  $P(k)=1-e^{-k^2/2N}$", zorder=4)

    for name in HASH_FUNCTIONS:
        data = np.sort(attempts[name][n_bits])
        # empirical probability: share of trials that had collided after k attempts
        ecdf = np.arange(1, len(data) + 1) / len(data)
        ax.step(np.concatenate(([0], data)), np.concatenate(([0], ecdf)), where="post",
                color=COLORS[name], linewidth=1.6, label=f"{LABELS[name]} (measured, {len(data)} trials)")

    k50 = math.sqrt(2 * math.log(2) * 2 ** n_bits)
    ax.axhline(0.5, color=GRID, linewidth=1, zorder=0)
    ax.annotate(f"50% at k = {k50:,.0f}  (theory)", xy=(k50, 0.5), xytext=(k50 * 1.35, 0.32),
                fontsize=8.5, color=TEXT2, arrowprops=dict(arrowstyle="-", color=TEXT2, lw=0.8))
    ax.set_xlim(0, k_max * 1.05)
    ax.set_ylim(0, 1.02)
    ax.set_xlabel(f"Number of attempts k  (n = {n_bits} bits, N = 2^{n_bits})")
    ax.set_ylabel("Probability of a collision")
    ax.set_title(f"Experiment 1: success probability for n = {n_bits}, measured vs theory",
                 color=TEXT, fontsize=12, loc="left", pad=10)
    ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v / 1000:.0f}k"))
    ax.legend(frameon=False, fontsize=9, loc="lower right")
    style(ax)
    save(fig, "fig2_success_probability.png")


# ---------------------------------------------------------------- figure 3

def fig3_speed(speed):
    sizes = sorted(next(iter(speed.values())))
    labels = [speed[HASH_FUNCTIONS[0]][s][2] for s in sizes]
    fig, ax = plt.subplots(figsize=(7.5, 4.6))
    x = np.arange(len(sizes))
    width = 0.19
    for i, name in enumerate(HASH_FUNCTIONS):
        values = [speed[name][s][0] for s in sizes]
        ax.bar(x + (i - 1.5) * (width + 0.01), values, width, color=COLORS[name],
               edgecolor="white", linewidth=1, label=LABELS[name])
    ax.set_xticks(x, labels)
    ax.set_yscale("log")
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:g}"))
    ax.set_xlabel("Message size")
    ax.set_ylabel("Throughput (MB/s, log scale, median of 10 runs)")
    ax.set_title("Experiment 3: hashing speed per function and message size",
                 color=TEXT, fontsize=12, loc="left", pad=10)
    ax.legend(frameon=False, fontsize=9, ncol=4, loc="upper left")
    ax.set_ylim(top=ax.get_ylim()[1] * 2.5)
    style(ax)
    ax.grid(axis="x", visible=False)
    save(fig, "fig3_speed.png")


# ---------------------------------------------------------------- extrapolation + figure 4

def extrapolation(speed):
    """Time of the generic birthday attack on each full function, at the measured
    speed, against the best known attack. Writes results/exp3_extrapolation.csv."""
    rows = []
    for name in HASH_FUNCTIONS:
        rate = speed[name][SPEED_SIZE_FOR_ATTACK][1]           # hashes per second
        bits = DIGEST_BITS[name]
        generic_work = expected_attempts(bits)                 # ~1.25 * 2^(bits/2)
        generic_s = generic_work / rate
        if name == "md5":
            attack_s = statistics.mean(FASTCOLL_SECONDS)
            attack_work = attack_s * rate                      # equivalent number of MD5 computations
            attack_note = "fastcoll, measured (mean of 10 runs)"
        elif name == "sha1":
            attack_work = 2 ** SHA1_ATTACK_LOG2
            attack_s = attack_work / rate
            attack_note = "2^61.2 computations (Leurent and Peyrin, 2020), at the measured speed"
        else:
            attack_work = attack_s = None
            attack_note = "no attack better than the birthday bound"
        rows.append({
            "function": name,
            "hashes_per_second": round(rate),
            "generic_log2_work": round(math.log2(generic_work), 2),
            "generic_seconds": f"{generic_s:.3e}",
            "generic_human": human_time(generic_s),
            "attack_log2_work": round(math.log2(attack_work), 2) if attack_work else "",
            "attack_seconds": f"{attack_s:.3e}" if attack_s else "",
            "attack_human": human_time(attack_s) if attack_s else "",
            "speedup_log2": round(math.log2(generic_s / attack_s), 1) if attack_s else "",
            "attack_note": attack_note,
        })

    with open(EXTRA_FILE, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(f"saved {EXTRA_FILE}")
    for r in rows:
        print(f"  {LABELS[r['function']]:9} generic: {r['generic_human']:>14}   "
              f"best attack: {r['attack_human'] or '-':>14}   gap: 2^{r['speedup_log2'] or '0'}")
    return rows


def tex(text):
    """'4.1 × 10^5 years' -> '4.1 × $10^{5}$ years' for the plot labels."""
    import re
    return re.sub(r"10\^(\d+)", r"$10^{\1}$", text)


def fig4_gap(rows):
    fig, ax = plt.subplots(figsize=(8, 4.4))
    y = np.arange(len(rows))[::-1]
    h = 0.34
    for yi, r in zip(y, rows):
        name = r["function"]
        g = float(r["generic_seconds"])
        ax.barh(yi + h / 2 + 0.01, g, h, color=COLORS[name], edgecolor="white")
        ax.text(g * 3, yi + h / 2 + 0.01, tex(f"birthday bound: {r['generic_human']}"),
                va="center", fontsize=8.5, color=TEXT,
                bbox=dict(facecolor="white", edgecolor="none", pad=1))
        if r["attack_seconds"]:
            a = float(r["attack_seconds"])
            ax.barh(yi - h / 2 - 0.01, a, h, color=COLORS[name], alpha=0.45,
                    hatch="////", edgecolor="white")
            ax.text(a * 3, yi - h / 2 - 0.01, tex(f"best attack: {r['attack_human']}"),
                    va="center", fontsize=8.5, color=TEXT,
                    bbox=dict(facecolor="white", edgecolor="none", pad=1))
        else:
            ax.text(1.5, yi - h / 2 - 0.01, "no better attack known", va="center",
                    fontsize=8.5, color=TEXT2, style="italic")

    ax.axvline(AGE_OF_UNIVERSE_S, color=TEXT2, linestyle=":", linewidth=1.2, zorder=0)
    ax.text(AGE_OF_UNIVERSE_S * 1.6, -0.62, "age of the universe", fontsize=8,
            color=TEXT2, va="center")
    ax.set_xscale("log")
    ax.set_xlim(1e-1, 1e45)
    ax.set_xticks([10.0 ** e for e in range(0, 45, 5)])
    ax.set_ylim(-0.8, len(rows) - 0.45)
    ax.set_yticks(y, [LABELS[r["function"]] for r in rows])
    ax.set_xlabel("Time to find a collision on one CPU core (seconds, log scale)")
    ax.set_title("Security gap: generic birthday attack vs best known attack",
                 color=TEXT, fontsize=12, loc="left", pad=10)
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(color="#999999", label="Generic attack, 1.25·2^(n/2) hashes at measured speed"),
                       Patch(facecolor="#999999", alpha=0.45, hatch="////", edgecolor="white",
                             label="Best known attack on the full function")],
              frameon=False, fontsize=8.5, loc="upper center", bbox_to_anchor=(0.5, -0.16), ncol=2)
    style(ax)
    ax.grid(axis="y", visible=False)
    save(fig, "fig4_security_gap.png")


def main():
    attempts = read_exp1()
    speed = read_speed()
    fig1_attempts(attempts)
    fig2_probability(attempts)
    fig3_speed(speed)
    rows = extrapolation(speed)
    fig4_gap(rows)


if __name__ == "__main__":
    main()

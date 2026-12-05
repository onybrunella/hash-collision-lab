# Split 3 – Performance and comparing results (Youssef)

Goal: measure the speed of each hash function, and draw every graph that sets the measurements of Experiments 1 and 2 against the theory of the Part 1 report.

---

## 1. Run it

From the root of the repository, with the virtual environment active:

```bash
python src/exp3_benchmark.py      # speed benchmark, about 1 min -> results/exp3_speed.csv
python src/exp3_plots.py          # 4 figures in figures/ + results/exp3_extrapolation.csv
```

Quick benchmark (5 repeats, no 100 MB message): `python src/exp3_benchmark.py --repeats 5 --no-large`

`exp3_plots.py` reads `results/exp1_birthday.csv` and `results/exp1_birthday_large.csv` (Split 1), `results/exp3_speed.csv` (Split 3) and the fastcoll timings of `docs/split2.md` (Split 2).

---

## 2. Benchmark method (`src/exp3_benchmark.py`)

- Message sizes: 64 B, 1 KB, 1 MB, 100 MB as planned, plus 16 B (the message size of Experiment 1).
- Each (function, size) is timed 10 times with `time.perf_counter()`; the figures use the median.
- Small messages are hashed in a batch lasting at least 0.2 s, then divided by the number of hashes, because a single 64 B hash is too short to time precisely.
- Output columns: `function, size_bytes, size_label, repeat, calls, seconds_per_hash, hashes_per_second, mb_per_second` (MB = 10^6 bytes).

**Machine used:** Intel Core i5-12450H (12th gen), Windows, Python 3.13.2.

Speeds depend on the machine. This CPU has SHA hardware instructions (Intel SHA extensions), so SHA-1 and SHA-256 are faster than MD5 here (about 2,000–2,300 MB/s against about 890 MB/s on large messages). On a CPU without them, MD5 is usually the fastest.

---

## 3. Figures (`figures/`)

| Figure | Shows | Data |
| --- | --- | --- |
| `fig1_birthday_attempts.png` | Mean attempts against √(πN/2) ≈ 1.25 · 2^(n/2), n = 16 to 40, log scale, with a measured/theory ratio panel and 95% confidence intervals | Split 1 |
| `fig2_success_probability.png` | Share of trials that found a collision after k attempts, against P(k) = 1 − e^(−k²/2N), n = 32 | Split 1 |
| `fig3_speed.png` | Throughput (MB/s) per function and message size | Split 3 |
| `fig4_security_gap.png` | Time of the generic birthday attack on the full function at the measured speed, against the best known attack | Splits 2 + 3 |

---

## 4. Extrapolation (`results/exp3_extrapolation.csv`)

Generic attack time = 1.25 · 2^(d/2) hashes (d = digest size) ÷ hashes per second measured on 64 B messages, one CPU core.

| Function | Generic attack | Best known attack | Gap |
| --- | --- | --- | --- |
| MD5 | ≈ 4.7 × 10^5 years | 2.8 s (fastcoll, measured by Split 2) | ≈ 2^42 |
| SHA-1 | ≈ 2.8 × 10^10 years | ≈ 5.0 × 10^4 years (2^61.2 hashes at the same speed) | ≈ 2^19 |
| SHA-256 | ≈ 7.7 × 10^24 years | none known | 0 |
| SHA3-256 | ≈ 1.1 × 10^25 years | none known | 0 |

Measured on an Intel Core i5-12450H (12th gen), Windows, Python 3.13.2, one core.

---

## 5. What the results show

- **Experiment 1 matches the theory.** Over all 560 trials per function, the measured mean is within 5% of √(πN/2) for all four functions (ratios 0.99 to 1.05), and the four functions cannot be told apart. Output size sets the maximum security.
- **The probability curve matches too.** For n = 32, the measured share of collisions follows 1 − e^(−k²/2N); the 50% point is near k ≈ 77,000 = √(2 ln 2 · 2^32).
- **Design decides whether the maximum is reached.** A generic collision on MD5 would take hundreds of thousands of years on one core; fastcoll finds one in seconds. SHA-1's best attack is ~2^19 times faster than brute force. SHA-256 and SHA3-256 have no gap.
- **Speed is not security.** SHA3-256 is the slowest here and SHA-256 is even faster than MD5 on this CPU, yet both are the secure ones.

Caveats to state in the report:

- The fastcoll time was measured on Split 2's laptop, the hash speed on the benchmark machine. The fastcoll time corresponds to about 2^22 MD5 computations at this speed, higher than the 2^16 of the best published attack: fastcoll is a practical tool, not the fastest attack known.
- The SHA-1 attack time is an estimate (2^61.2 ÷ measured speed). The real attacks used GPU clusters, not one CPU core.
- The hashes per second of Experiment 1 (`seconds` column) are slower than the benchmark because of the Python loop and the dict, so only the benchmark is used for speed.

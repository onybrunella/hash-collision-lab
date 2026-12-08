# hash-collision-lab

**Collision Resistance in Cryptographic Hash Functions: Theory vs. Practice**

Group project for *Network and Information Systems Security* (SRSI), Master in Computer Engineering, Iscte – University Institute of Lisbon, 2026/2027.
Teacher: José André Moura.

## Goal

We study whether the collision resistance of a cryptographic hash function depends on its **output size** or on its **internal design**, by comparing MD5, SHA-1, SHA-256 and SHA3-256.

- **Part 1 (theory):** a systematic literature review of collision attacks, a comparison of related works, and the security gap between the generic birthday bound and the best known attack.
- **Part 2 (practice):** three Python experiments: birthday attacks on truncated outputs, verification of real collisions (SHAttered, MD5 with fastcoll), and performance measurements.

**Final report:** [`report/Final_Project_Report.pdf`](report/Final_Project_Report.pdf) · **Video presentation:** [`report/Video_Presentation.mp4`](report/Video_Presentation.mp4)

## Repository structure

| Folder / file | Content |
| --- | --- |
| `report/` | Final report (Parts 1 and 2), Part 1 report, video presentation, summary of the Part 2 results |
| `src/` | Code of the three experiments |
| `tests/` | pytest suite (15 checks) |
| `results/` | CSV results of the experiments |
| `figures/` | Figures used in the report |
| `data/` | Colliding files: SHAttered PDFs (SHA-1) and our fastcoll pair (MD5) |
| `docs/` | Literature review (search queries, screening of 2,139 records, 12 primary studies), project proposal, notes of each team member |
| `run_all.py` | Reruns Experiments 1 and 2 and the tests |
| `demo_exp1.py` | Short demo of Experiment 1 (one collision on 32 bits of MD5, under one second) |

## How to run

From the repository root, with a Python virtual environment active:

```sh
python -m pip install -r requirements.txt
python run_all.py          # Experiments 1 and 2, then pytest (about 1 minute)
python demo_exp1.py        # short demo of Experiment 1
python -m pytest -rs       # tests only, on the existing results and files
```

| Experiment | Script | Output |
| --- | --- | --- |
| 1. Birthday attack on truncated hashes | `src/birthday.py`, `src/run_exp1.py` | `results/exp1_birthday.csv`, `results/exp1_birthday_large.csv` |
| 2. Verification of real collisions | `src/exp2_verify_collisions.py` | `results/exp2_collisions.csv` |
| 3. Performance and attack cost | `src/exp3_benchmark.py`, `src/exp3_plots.py` | `results/exp3_speed.csv`, `results/exp3_extrapolation.csv`, `figures/` |

Experiment 1 uses a fixed seed for each trial, so every run gives the same numbers of attempts.

## Main results

**Part 1: security gap from the literature review**

| Function | Generic bound | Best known collision attack (full function) | Security gap |
| --- | --- | --- | --- |
| MD5 | 2^64 | ≈ 2^16 | ≈ 48 bits |
| SHA-1 | 2^80 | ≈ 2^61.2 | ≈ 19 bits |
| SHA-256 | 2^128 | none known | 0 |
| SHA3-256 | 2^128 | none known | 0 |

**Part 2: experiments**

- **Experiment 1:** on outputs truncated to 16–40 bits, all four functions follow the birthday bound 1.25 · 2^(n/2). Pooled over the four functions, the mean cost stays within 4.4% of theory at every size (2,240 collisions recorded).
- **Experiment 2:** the SHAttered PDFs collide only for SHA-1 and our fastcoll files only for MD5, also after adding a common suffix. SHA-256 and SHA3-256 were never fooled.
- **Experiment 3:** a generic collision on full MD5 would take about 4.7 × 10^5 years on one CPU core, against 2.8 s with fastcoll (about 2^42 times faster).

**Conclusion:** the output size sets the maximum collision resistance; the internal design decides whether this maximum is reached.

More details: [`report/pratical_part_results.md`](report/pratical_part_results.md).

## Resources

- Final report: [`report/Final_Project_Report.pdf`](report/Final_Project_Report.pdf); Part 1 report: [`report/Collision_Resistance_Hash_Functions_Report.pdf`](report/Collision_Resistance_Hash_Functions_Report.pdf)
- Literature review (search strings, screening, 12 primary studies): [`docs/literature-review/`](docs/literature-review/)
- NIST FIPS 180-4, *Secure Hash Standard* (SHA-1, SHA-256): https://doi.org/10.6028/NIST.FIPS.180-4
- NIST FIPS 202, *SHA-3 Standard*: https://doi.org/10.6028/NIST.FIPS.202
- RFC 1321, *The MD5 Message-Digest Algorithm*: https://www.rfc-editor.org/rfc/rfc1321
- SHAttered, first SHA-1 collision (Stevens et al., 2017): paper https://eprint.iacr.org/2017/190, colliding PDFs https://marc-stevens.nl/research/shattered.io/
- SHA-1 is a Shambles, chosen-prefix collision (Leurent and Peyrin, 2020): https://sha-mbles.github.io
- HashClash / fastcoll (Stevens): https://marc-stevens.nl/research/hashclash/
- Python `hashlib` documentation: https://docs.python.org/3/library/hashlib.html

## Authors

- Anthonin Bleuse (145881)
- Sandra Amurao (146859)
- Brunella Andriatsahavojaona (145880)
- Youssef Malki (146347)

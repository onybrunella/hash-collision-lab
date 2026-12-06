# Collision Resistance in Cryptographic Hash Functions

**Part 2 — Experimental results**

Anthonin Bleuse, Sandra Amurao, Brunella Andriatsahavojaona and Youssef Malki  
Network and Information Systems Security · Iscte

The practical work examines how digest length and hash design affect collision resistance. It compares measured search effort on truncated digests with the birthday bound from the theoretical report, then examines known collisions on full MD5 and SHA-1. [Part 1 report](Collision_Resistance_Hash_Functions_Report.pdf)

## Split 1 — Collisions on truncated hashes (Brunella Andriatsahavojaona)

For each trial, the program hashed 16-byte messages until two distinct messages shared the same first *n* digest bits. The table shows the mean number of hash attempts for each function and the theoretical mean from Equation (2) of Part 1, approximately √(π × 2ⁿ / 2).

| Bits kept | Trials per function | MD5 | SHA-1 | SHA-256 | SHA3-256 | Theoretical mean |
|---:|---:|---:|---:|---:|---:|---:|
| 16 | 100 | 320.0 | 339.5 | 316.5 | 337.1 | 320.8 |
| 20 | 100 | 1,261.2 | 1,231.3 | 1,219.5 | 1,358.2 | 1,283.4 |
| 24 | 100 | 5,041.9 | 4,637.8 | 5,077.3 | 5,267.6 | 5,133.6 |
| 28 | 100 | 19,964.7 | 22,884.1 | 20,422.2 | 22,513.0 | 20,534.3 |
| 32 | 100 | 80,896.8 | 80,307.6 | 96,709.6 | 83,872.9 | 82,137.2 |
| 36 | 30 | 328,452.6 | 351,594.6 | 318,134.6 | 366,864.8 | 328,548.8 |
| 40 | 30 | 1,381,931.5 | 1,352,171.3 | 1,471,922.0 | 1,198,977.9 | 1,314,195.1 |

Pooling the four functions at each digest length, the mean differed from theory by at most 4.44%. The pooled mean increased from 328.3 attempts at 16 bits to 1,351,250.7 at 40 bits. Each additional four bits multiplied the observed mean by about four. The differences among individual algorithms varied across lengths. These results describe generic searches on truncated digests. [Standard trials](../results/exp1_birthday.csv) · [Extended trials](../results/exp1_birthday_large.csv)

## Split 2 — Verification of full-hash collisions (Sandra Amurao)

The experiment recomputed all four digests for the two distinct SHAttered PDFs and the two distinct FastColl binary files. It also checked variants of both pairs with a common suffix.

| File pair | MD5 | SHA-1 | SHA-256 | SHA3-256 |
|---|---|---|---|---|
| SHAttered PDFs | Different | Equal | Different | Different |
| FastColl binaries | Equal | Different | Different | Different |
| SHAttered PDFs with suffix | Different | Equal | Different | Different |
| FastColl binaries with suffix | Equal | Different | Different | Different |

The original SHAttered PDFs shared SHA-1 digest `38762cf7f55934b34d179ae6a4c80cadccbb7f0a`. The original FastColl binaries shared MD5 digest `f11b51b1b72ee415e020d5c34de9da09`. The corresponding collision persisted after the common suffix was added. SHA-256 and SHA3-256 gave different digests for all four pairs tested. [File comparison CSV](../results/exp2_collisions.csv) · [Split 2 notes](../docs/split2.md)

Ten FastColl runs on an Intel Core Ultra 7 256V averaged 2.80 seconds, with a median of 1.70 seconds and a range from 0.26 to 8.01 seconds. This measures the runtime of the targeted MD5 collision tool. [Timing measurements](../docs/split2.md#timings-10-runs)

## Split 3 — Performance and comparison with theory (Youssef Malki)

TODO

## Split 4 — Validation and reproducibility (Anthonin Bleuse)

The pytest suite checks MD5, SHA-1, SHA-256 and SHA3-256 against official vectors. It checks 8-bit truncation on the byte sequence `BA 78`, with expected prefix `BA`. It also rereads all 2,240 collision records across the two Split 1 CSVs, verifies that each pair contains distinct messages and recomputes the digest prefixes. Eight further cases compare the four original files against `md5sum` and `sha1sum`. [Validation suite](../tests/test_birthday.py)

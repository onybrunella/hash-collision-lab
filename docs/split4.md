# Split 4 — Prototype validation and integration

The goal is to check the results produced by Splits 1 and 2, make the experiments easy to rerun, and assemble the practical report.

## 1. Validate the results with pytest

| Check | What the test verifies |
|---|---|
| Official hash vectors | Compares the digests produced by `hashlib` with published values for MD5, SHA-1, SHA-256 and SHA3-256. [RFC 1321, Appendix A.5](https://www.rfc-editor.org/rfc/rfc1321#appendix-A.5) · [NIST example values](https://csrc.nist.gov/projects/cryptographic-standards-and-guidelines/example-values) |
| Split 1 collisions | Checks all 2,240 records in the two birthday experiment CSVs. Each record must contain distinct messages whose recalculated digests share the first `n` bits. |
| 8-bit truncation | Passes the two bytes `BA 78` to `truncate()` and checks that the result is `0xBA`. |
| Split 2 file hashes | Compares the Python MD5 and SHA-1 digests of the four original files with `md5sum` and `sha1sum`. There are eight file and algorithm combinations. |

From the repository root with the virtual environment active, run:

```sh
python -m pytest -v -rs
```

The file hash checks require both tools on `PATH`. When a tool is unavailable, pytest marks the corresponding checks as skipped and `-rs` shows the reason. [Test file](../tests/test_birthday.py) · [Setup instructions](../README.md#run-the-practical-experiments)

## 2. Rerun the experiments

```sh
python -m pip install -r requirements.txt
python run_all.py
```

`run_all.py` calls the two available experiments and then runs pytest. Split 1 regenerates the 16–32-bit results, and Split 2 regenerates the file comparison table. The tests also check the existing 36–40-bit CSV. Split 1 already uses the trial number as its random seed, so the same setup reproduces the input pairs and attempt counts. Elapsed times can vary between runs. [Run script](../run_all.py) · [Split 1 script](../src/run_exp1.py)

import csv
import hashlib
import shutil
import subprocess
from pathlib import Path

import pytest
from src.birthday import *
from src.exp2_verify_collisions import hash_file

def test_md5_official_vector():
    message = b"abc"
    expected = "900150983cd24fb0d6963f7d28e17f72"

    actual = hashlib.md5(message).hexdigest()

    assert actual == expected

def test_sha1_official_vector():
    message = b"abc"
    expected = "a9993e364706816aba3e25717850c26c9cd0d89d"

    assert hashlib.sha1(message).hexdigest() == expected

    message = b"abcdbcdecdefdefgefghfghighijhijkijkljklmklmnlmnomnopnopq"
    expected = "84983e441c3bd26ebaae4aa1f95129e5e54670f1"

    assert hashlib.sha1(message).hexdigest() == expected


def test_sha256_official_vector():
    message = b"abc"
    expected = "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"

    assert hashlib.sha256(message).hexdigest() == expected

    message = b"abcdbcdecdefdefgefghfghighijhijkijkljklmklmnlmnomnopnopq"
    expected = "248d6a61d20638b8e5c026930c3e6039a33ce45964ff2167f6ecedd419db06c1"

    assert hashlib.sha256(message).hexdigest() == expected


def test_sha3_256_official_vector():
    message = b""
    expected = "a7ffc6f8bf1ed76651c14756a061d662f580ff4de43b49fa82d80a4b80f8434a"

    assert hashlib.sha3_256(message).hexdigest() == expected

def test_truncate_to_8_bits():
    digest = bytes.fromhex("ba78")
    assert truncate(digest, 8) == 0xBA


@pytest.mark.parametrize("filename", ["exp1_birthday.csv", "exp1_birthday_large.csv"])
def test_split1_reported_collisions(filename):
    path = Path(__file__).resolve().parents[1] / "results" / filename
    with path.open(newline="", encoding="utf-8") as file:
        rows = list(csv.DictReader(file))

    assert rows, f"{filename}: no results found"

    for row in rows:
        algorithm = row["function"]
        bits = int(row["n"])
        message_a = bytes.fromhex(row["msg1_hex"])
        message_b = bytes.fromhex(row["msg2_hex"])
        case = f"{filename}, {algorithm}, n={bits}, try {row['trial']}"

        assert message_a != message_b, f"{case}: same messages"

        digest_a = hashlib.new(algorithm, message_a).digest()
        digest_b = hashlib.new(algorithm, message_b).digest()
        assert 1 <= bits <= len(digest_a) * 8, f"{case}: invalid number of bits"

        prefix_a = truncate(digest_a, bits)
        prefix_b = truncate(digest_b, bits)

        assert prefix_a == prefix_b, f"{case}: no collision found"


@pytest.mark.parametrize("algorithm", ["md5", "sha1"])
@pytest.mark.parametrize(
    "filename",
    ["md5_a.bin", "md5_b.bin", "shattered-1.pdf", "shattered-2.pdf"],
)
def test_split2_file_hash_matches_system_tool(algorithm, filename):
    data_dir = Path(__file__).resolve().parents[1] / "data"
    command = f"{algorithm}sum"
    executable = shutil.which(command)
    if executable is None:
        pytest.skip(f"{command} est introuvable dans le PATH")

    result = subprocess.run(
        [executable, "--binary", filename],
        cwd=data_dir,
        check=True,
        capture_output=True,
        text=True,
    )
    expected = result.stdout.split()[0].lower()

    assert hash_file(data_dir / filename, algorithm) == expected


"""Short live demo of Experiment 1: one collision on the first 32 bits of MD5."""
import hashlib
import sys

sys.path.insert(0, "src")
from birthday import expected_attempts, find_collision

N_BITS = 32
attempts, duration, m1, m2 = find_collision("md5", N_BITS, 9)

print(f"Collision on the first {N_BITS} bits of MD5")
print(f"attempts: {attempts:,}   time: {duration:.2f} s   theory: {expected_attempts(N_BITS):,.0f}")
print()
print("message 1:", m1.hex(), "-> MD5", hashlib.md5(m1).hexdigest())
print("message 2:", m2.hex(), "-> MD5", hashlib.md5(m2).hexdigest())

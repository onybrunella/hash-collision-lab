import pytest

from src.exp2_verify_collisions import main as run_exp2
from src.run_exp1 import main as run_exp1


def main():
    run_exp1()
    run_exp2()
    return pytest.main(["tests", "-rs"])


if __name__ == "__main__":
    raise SystemExit(main())

"""The development generator must not depend on global random state."""

import random

from scripts.generate_gh001_benchmark import generate_cases


def test_gh001_generator_is_reproducible():
    first = generate_cases()
    random.seed(999)
    assert generate_cases() == first

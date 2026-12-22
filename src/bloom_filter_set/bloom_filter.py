"""A Bloom filter built from scratch: a probabilistic data
structure for set membership testing that can have false positives
(claiming an item was added when it wasn't) but never false
negatives (an item that really was added is always reported as
present) - the standard space/accuracy trade-off that makes Bloom
filters useful for huge sets where storing every item exactly would
be impractical."""

from __future__ import annotations

import hashlib
import math

__all__ = ["BloomFilter"]


class BloomFilter:
    def __init__(self, expected_items: int, false_positive_rate: float) -> None:
        if expected_items < 1:
            raise ValueError("expected_items must be at least 1")
        if not 0 < false_positive_rate < 1:
            raise ValueError("false_positive_rate must be between 0 and 1 (exclusive)")

        # The standard formulas for the optimal bit-array size and
        # number of hash functions given a target false-positive
        # rate: minimizing the false-positive probability for a
        # fixed number of items leads to exactly k = (m/n)*ln(2)
        # hash functions, and m derived from solving the
        # false-positive-rate formula for the desired rate.
        self.size = max(1, math.ceil(-(expected_items * math.log(false_positive_rate)) / (math.log(2) ** 2)))
        self.num_hash_functions = max(1, round((self.size / expected_items) * math.log(2)))
        self._bits = bytearray((self.size + 7) // 8)
        self._item_count = 0

    def _hash_positions(self, item: str) -> list[int]:
        # Double hashing (Kirsch-Mitzenmacher): combining two
        # independent hash values as h1 + i*h2 for i in
        # range(num_hash_functions) simulates k independent hash
        # functions using only two real hash computations, which is
        # both simpler and faster than computing k genuinely
        # separate hashes, while remaining statistically sound for
        # this purpose.
        digest = hashlib.sha256(item.encode("utf-8")).digest()
        h1 = int.from_bytes(digest[:16], "big")
        h2 = int.from_bytes(digest[16:], "big")
        return [(h1 + i * h2) % self.size for i in range(self.num_hash_functions)]

    def add(self, item: str) -> None:
        for position in self._hash_positions(item):
            self._bits[position // 8] |= 1 << (position % 8)
        self._item_count += 1

    def __contains__(self, item: str) -> bool:
        return all(self._bits[position // 8] & (1 << (position % 8)) for position in self._hash_positions(item))

    @property
    def estimated_false_positive_rate(self) -> float:
        """The current estimated false-positive probability given
        how many items have actually been added so far - this rises
        above the originally requested target rate as more items
        than `expected_items` are inserted, since the bit array
        fills up and more hash collisions become likely."""
        if self._item_count == 0:
            return 0.0
        return (1 - math.exp(-self.num_hash_functions * self._item_count / self.size)) ** self.num_hash_functions

import pytest

from bloom_filter_set import BloomFilter


class TestConstruction:
    def test_expected_items_less_than_one_raises(self):
        with pytest.raises(ValueError):
            BloomFilter(0, 0.01)

    @pytest.mark.parametrize("rate", [0, 1, -0.1, 1.5])
    def test_a_false_positive_rate_outside_zero_to_one_raises(self, rate):
        with pytest.raises(ValueError):
            BloomFilter(100, rate)


class TestNoFalseNegatives:
    def test_every_added_item_is_always_reported_as_present(self):
        """The one guarantee a Bloom filter must never violate: an
        item that really was added is always reported present, no
        matter how full the filter gets. False positives are an
        accepted trade-off; false negatives are not."""
        bloom = BloomFilter(100, 0.05)
        items = [f"item-{i}" for i in range(100)]
        for item in items:
            bloom.add(item)
        assert all(item in bloom for item in items)

    def test_an_empty_filter_reports_everything_as_absent(self):
        bloom = BloomFilter(100, 0.05)
        assert "anything" not in bloom


class TestFalsePositiveRate:
    def test_the_observed_false_positive_rate_is_close_to_the_target(self):
        """The core statistical correctness check for a Bloom
        filter: with a filter sized for the actual number of items
        inserted, the observed rate of false positives on items
        never added should land reasonably close to the requested
        target rate - this is the entire point of the optimal
        size/hash-count formulas used during construction."""
        target_rate = 0.02
        bloom = BloomFilter(expected_items=500, false_positive_rate=target_rate)
        for i in range(500):
            bloom.add(f"real-item-{i}")

        false_positives = sum(1 for i in range(5000) if f"absent-item-{i}" in bloom)
        observed_rate = false_positives / 5000
        assert observed_rate < target_rate * 3  # generous bound around the target

    def test_estimated_false_positive_rate_is_zero_before_any_insertion(self):
        bloom = BloomFilter(100, 0.05)
        assert bloom.estimated_false_positive_rate == 0.0

    def test_estimated_false_positive_rate_increases_as_more_items_are_added(self):
        bloom = BloomFilter(100, 0.05)
        rates = [bloom.estimated_false_positive_rate]
        for i in range(100):
            bloom.add(f"item-{i}")
            rates.append(bloom.estimated_false_positive_rate)
        assert rates == sorted(rates)

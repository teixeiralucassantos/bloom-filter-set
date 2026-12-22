# bloom-filter-set

A probabilistic Bloom filter for set membership testing, built
entirely from scratch: a compact bit array that can have false
positives (claiming an absent item might be present) but never
false negatives (an item genuinely added is always reported
present) - the classic space/accuracy trade-off used for things
like web-crawler visited-URL tracking or spell-checker dictionaries,
where storing every item exactly would be far too large.

## Decisions worth knowing

- **Two real hash computations simulate k independent hash
  functions via double hashing** (`h1 + i * h2` for
  `i in range(k)`), the well-known Kirsch-Mitzenmacher technique,
  rather than literally computing k separate hashes. This is both
  simpler to implement correctly and considerably faster, while
  remaining statistically sound for Bloom filter purposes.
- **The bit-array size and number of hash functions are computed
  from the standard optimal formulas** given the expected item
  count and a target false-positive rate, rather than left as
  arbitrary parameters the caller has to tune by hand - getting
  these two numbers right from the target rate is the entire reason
  a Bloom filter works as well as it does for its size.
- **No false negatives is treated as the one invariant that must
  never be violated**, tested directly and explicitly, while false
  positives are tested only statistically (checking the *rate* is
  close to the target, not that there are literally none) - this
  mirrors the actual guarantee a Bloom filter makes, rather than
  testing it as if it had no error rate at all.

## Usage

```python
from bloom_filter_set import BloomFilter

visited = BloomFilter(expected_items=10_000, false_positive_rate=0.01)
visited.add("https://example.com/page")
"https://example.com/page" in visited       # True (always, for added items)
"https://example.com/never-added" in visited  # usually False, rarely a false positive
```

## Tests

`pytest` (10 tests) plus an end-to-end demo: a web-crawler-style
visited-URL filter with 50,000 added URLs, confirming zero false
negatives among them, checking 100,000 never-added URLs land close
to the 1% target false-positive rate, and comparing the filter's
storage footprint against storing every URL directly.

- `test_every_added_item_is_always_reported_as_present` and the
  demo's 50,000-URL no-false-negative check are the strongest
  possible verification of the one guarantee this data structure
  must never break.

## Known limitations

- This Bloom filter supports only `add` and membership testing;
  there is no way to remove an item once added (a standard
  limitation of basic Bloom filters - a counting Bloom filter would
  be needed to support deletion, and is out of scope here).
- The false-positive rate is only accurate near the `expected_items`
  count the filter was sized for; inserting significantly more
  items than that will make the actual false-positive rate climb
  well above the originally requested target, as `estimated_false_positive_rate`
  reflects.

# Committee recall · pre-fit review

The [protocol](../../../research/COMMITTEE_RECALL_20261219.md) and [producer](../../../../scripts/committee_recall.py) agree on the Sunday cutoff, seven-day event window, borrowing weights, fixed review capacities, separate queue for the previously unscored subset, and both cluster calculations. No blocking discrepancy was identified in the code review. The [independent reviewer](../../../../scripts/review_committee_recall.py) imports no scoring, model or source module from Momentum. This preflight used code, protocol, archive file digests and synthetic data. It did not read the archived event rows, fit a real model or evaluate a real forecast.

## Checks before registration

- Training sees the archived cell counts and comparator. Prediction sees the frozen table and features without outcome offsets. It writes both rankings and boundary ties before the scoring container receives the offsets. Run lengths and terminal dates supply retrospective eligibility information. They are excluded from the probability lookup.
- The primary budget gives up to 20 reviews per eligible Sunday within the 119th subset. It is a separate queue. Its alerts do not identify the subset's share of a combined queue. Repeated weeks count separately. Equal probabilities use the ascending canonical bill ID as a fixed tie-breaker.
- Deltas for alert measures compare pooled minus reference. Brier gain has the reverse sign. A lower-threshold comparison holds the model fixed. Each cluster interval includes zero-contribution clusters and remains undefined for an undefined ratio or fewer than two clusters.
- Public replay is conditional on the archived legislative roster, family assignments, prior exposure flags, dated notices, events and stops. Unseen links, missing records and uncertain publication timing cannot be resolved by this arithmetic. The retrospective study includes previously examined outcomes. An independent future intake would need a separate consecutive census, availability evidence, timestamped issuance and missing-case ledger.

## Synthetic validation

All nine [reviewer tests](../../../../tests/test_review_committee_recall.py) passed in regular and optimized Python in the registered offline image. They cover Sunday and terminal-day timing, age bands, duplicate notices, missing pooling levels, bad offsets, boundary ties, small queues, calibration, zero-contribution clusters, undefined ratios, missing fields and extreme selections.

An additional in-memory compatibility check used two synthetic Sundays, 60 bills each, 20 families, both arms and all seven rules. Across those records the verifier agreed with the producer on 200 published ranks, all 16 capacity boundaries, the metrics and uncertainty, and five populated error slots plus one empty slot. The first attempt to generate this synthetic fixture expected a Sunday on the empty slot and failed with a key error. The corrected fixture used the specified NA fields. This fixture issue required no producer or reviewer changes. These checks establish no empirical model performance.

From the repository root with the pinned image already available, run

```sh
image=sha256:aa4a57ef3b8da39798138f4140e95cd2058cb1e0b02f0f6482c17b1a33dbd515
docker run --rm --network none --read-only --cap-drop ALL --security-opt no-new-privileges \
    --memory 1g --tmpfs /tmp:rw,noexec,nosuid,size=128m \
    -v "$PWD/scripts/review_committee_recall.py:/study/scripts/review_committee_recall.py:ro" \
    -v "$PWD/tests/test_review_committee_recall.py:/study/tests/test_review_committee_recall.py:ro" \
    --entrypoint /bin/sh "$image" -c 'python -B -m unittest tests.test_review_committee_recall -q && python -O -B -m unittest tests.test_review_committee_recall -q'
```

The reviewer SHA-256 is `d41ca9f3801d9cc9f44232ea5dec7972ec8d4606a7d9aa29db1668192e3aa129`. The test SHA-256 is `571687b3e3f489ec5a561463f36bdba2c1f1bd665841a55eea105bf6ed5b5bce`. The registered replay requires the score and trace locks. No post-score conclusion belongs to this record.

"""Diagnostic only. Inspect a fixed sample of unselected House meeting IDs.

This deliberately uses a separate cache and never updates either notice ledger.
"""
import argparse
from collections import Counter
from functools import partial
from pathlib import Path

from .agenda_house import export
from .agenda_house_capture import digest, pack, save
from .expanded_house import record
from .expanded_house_events import OUT, EventSources, event, selection

SEED = "expanded-house-omissions-20261219:"
N = 80
FIELDS = ("rank", "event", "indexed", "congress", "panel", "meeting", "kind", "status",
          "reason", "bill_docs", "numbered_docs", "eligible_docs", "unique_bills", "eligible_ids",
          "document_reasons", "sha256")


def sample(indexed, selected, size=N):
    eligible = sorted(set(indexed)-set(selected), key=lambda key: (digest((SEED+key).encode()), key))
    return eligible[:size]


def inspect(source, locations, old, indexed, rank_and_key):
    rank, key = rank_and_key
    raw = event(source, key, locations, old)
    row, docs = record(raw, key, indexed[key])
    ids = sorted({d["id"] for d in docs if d["reason"] == "eligible"})
    counts = Counter(d["reason"] for d in docs)
    return dict(rank=rank, event=key, indexed=row["indexed"], congress=row["congress"],
                panel=row["panel"], meeting=row["meeting"], kind=row["kind"], status=row["status"],
                reason=row["reason"], bill_docs=len(docs), numbered_docs=sum(bool(d["id"]) for d in docs),
                eligible_docs=counts["eligible"], unique_bills=len(ids), eligible_ids=" | ".join(ids),
                document_reasons=" | ".join(f"{k}={v}" for k, v in sorted(counts.items())),
                sha256=digest(raw) if raw else "")


def build(out, download=False, publish=None):
    _, selected, locations, old, indexed, _ = selection(EventSources(out))
    keys = sample(indexed, selected)
    dest = out / "omission-check"
    source = EventSources(dest, download, spacing=2.0, prior=None)
    read = partial(inspect, source, locations, old, indexed)
    rows = []
    for pair in enumerate(keys, 1):
        rows.append(read(pair))
        if len(rows) % 10 == 0:
            print("Omissions", len(rows), "of", len(keys), flush=True)
    outputs = {"omissions.tsv": export(FIELDS, rows), "omission-sources.json": pack(source.index)}
    manifest = dict(seed=SEED, requested=N, sample_size=len(rows), population=len(set(indexed)-set(selected)),
                    without_xml=sum(not r["sha256"] for r in rows),
                    meetings_with_br=sum(bool(r["bill_docs"]) for r in rows),
                    meetings_with_number=sum(bool(r["numbered_docs"]) for r in rows),
                    meetings_with_advance_notice=sum(bool(r["eligible_docs"]) for r in rows),
                    bill_pairs=sum(r["unique_bills"] for r in rows),
                    eligible_meetings=sum(r["reason"] == "eligible" for r in rows),
                    http_status=dict(Counter(x["status"] for x in source.index.values())),
                    files={k: digest(v) for k, v in outputs.items()})
    outputs["omission-summary.json"] = pack(manifest)
    for name, data in outputs.items():
        save(dest/name, data)
        if publish:
            publish.mkdir(exist_ok=True, parents=True)
            save(publish/name, data)
    print(pack(manifest).decode())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=OUT)
    parser.add_argument("--download", action="store_true")
    parser.add_argument("--publish", type=Path)
    args = parser.parse_args()
    build(args.out, args.download, args.publish)

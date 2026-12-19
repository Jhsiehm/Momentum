"""Join only checkpoint-visible inputs. Actual future dates are reserved for score-time clusters."""
from bisect import bisect_left, bisect_right
from collections import defaultdict, Counter
import csv
from datetime import date
from functools import lru_cache
import json
from math import log1p, isfinite
from pathlib import Path

from engine import stage_backtest as v1

check = v1.require
WORK = ("hearing", "markup", "consideration", "order")
SCHEDULE = ("hearing", "markup", "other")


def table(path):
    with path.open() as f:
        yield from csv.DictReader(f, delimiter="\t", strict=True)


@lru_cache(None)
def day(s):
    return date.fromisoformat(s).toordinal()


def term(bid):
    c = int(bid.split("-")[1])
    return day(f"{1787+2*c}-01-03"), day(f"{1789+2*c}-01-03")


def timeline(rows):
    index = sorted(set(rows))
    return [x[0] for x in index], index


def interval(series, start, end):
    dates, data = series
    return data[bisect_left(dates, start):bisect_right(dates, end)]


class Agendas:
    def __init__(self, inventory, events, notices, panels):
        self.inventory, self.own, self.named, self.dates = {}, defaultdict(list), defaultdict(list), defaultdict(set)
        introduced = defaultdict(set)
        for r in inventory:
            if not r["intro"]:
                continue
            bid = r["id"]
            check(bid not in self.inventory, "Duplicate inventory")
            keys = tuple(p for p in r["panels"].split("|") if p != "unknown")
            self.inventory[bid] = day(r["intro"]), keys
            for panel in keys:
                introduced[panel, day(r["intro"])].add(bid)
        self.introduced = introduced
        indexed, meetings = defaultdict(list), defaultdict(list)
        for r in events:
            bid, panel, kind, d = r["id"], r["panel"], r["kind"], day(r["day"])
            check(kind in (*WORK, "referral") and self.inventory[bid][0] <= d < term(bid)[1], "Invalid event")
            self.own[bid].append((d, panel, kind))
            if kind != "referral":
                self.dates[bid].add(r["day"])
            if panel != "unknown":
                indexed[panel].append((d, bid, kind))
        self.actions = {k: timeline(v) for k, v in indexed.items()}
        self.gaps = Counter()
        for r in notices:
            bid = r["id"]
            a, m, kind = day(r["available"]), day(r["meeting"]), r["kind"]
            check(kind in SCHEDULE and a < m, "Invalid named notice")
            if bid not in self.inventory or not self.inventory[bid][0] <= a < m < term(bid)[1]:
                self.gaps["outside_bill_life"] += 1
                continue
            self.named[bid].append((a, m, kind))
            self.dates[bid].add(r["meeting"])
        for r in panels:
            a, m, kind = day(r["available"]), day(r["meeting"]), r["kind"]
            check(kind in SCHEDULE and a < m and len(r["panel"]) == 6, "Invalid panel posting")
            meetings[r["panel"][:4].lower()+"00"].append((m, a, kind))
        self.upcoming = {k: timeline(v) for k, v in meetings.items()}

    @lru_cache(maxsize=60000)
    def panel(self, key, cut):
        prior = interval(self.actions.get(key, ([], [])), cut-90, cut)
        future = interval(self.upcoming.get(key, ([], [])), cut+1, cut+14)
        return (prior, {(d, k) for d, a, k in future if a < cut})

    def values(self, bid, checkpoint):
        cut = day(checkpoint)
        intro, panels = self.inventory[bid]
        check(intro <= cut < term(bid)[1], "Invalid checkpoint")
        known = [(d, panel, k) for d, panel, k in self.own.get(bid, ()) if d <= cut]
        days = {k: sorted({d for d, _, t in known if t == k}) for k in (*WORK, "referral")}
        sessions = sorted({d for d, _, k in known if k in WORK})
        meeting = dict(work_days=log1p(len(sessions)), repeated=int(len(sessions) > 1),
                       hearings=log1p(len(days["hearing"])), markups=log1p(len(days["markup"])),
                       markup_14=int(any(d >= cut-14 for d in days["markup"])),
                       ordered_today=int(cut in days["order"]),
                       hearing_then_markup=int(bool(days["hearing"] and days["markup"]
                                                     and min(days["hearing"]) < max(days["markup"]))),
                       markup_age=log1p(cut-max(days["markup"])) if days["markup"] else 0.)
        peers, comparable, upcoming = set(), set(), set()
        for key in set(panels) | {p for _, p, _ in known if p != "unknown"}:
            past, soon = self.panel(key, cut)
            peers.update((d, other, k) for d, other, k in past if other != bid)
            comparable.update(self.introduced.get((key, intro), ()))
            upcoming.update(soon)
        comparable.discard(bid)
        # Same-day observations enter only at the close of the checkpoint. Historical loads stop yesterday.
        work = [(d, other, k) for d, other, k in peers if k in WORK and d < cut]
        meeting.update(panel_days_90=log1p(len({d for d, _, _ in work})),
                       other_bills_30=log1p(len({b for d, b, _ in work if d >= cut-30})),
                       panel_hearing_days=log1p(len({d for d, _, k in work if k == "hearing"})),
                       panel_markup_days=log1p(len({d for d, _, k in work if k == "markup"})),
                       panel_order_days=log1p(len({d for d, _, k in work if k == "order"})),
                       active_week=int(any(d >= cut-7 for d, _, _ in work)))
        sub = {other for d, other, k in peers if d == cut and k == "referral"}
        same = {other for d, other, k in peers if d == cut and k in WORK}
        batches = dict(same_panel_introduced=log1p(len(comparable)),
                       subreferral=int(bool(days["referral"])), subreferral_today=int(cut in days["referral"]),
                       subreferral_cluster=int(bool(sub) and cut in days["referral"]),
                       other_subreferrals=log1p(len(sub)), other_work=log1p(len(same)),
                       shared_meeting=int(bool(same) and cut in sessions))
        direct = {(m, k) for a, m, k in self.named.get(bid, ()) if a < cut < m <= cut+14}
        advance = dict(named=int(bool(direct)), named_7=int(any(d <= cut+7 for d, _ in direct)),
                       panel_days=log1p(len({d for d, _ in upcoming})),
                       panel_7=int(any(d <= cut+7 for d, _ in upcoming)))
        for k in SCHEDULE:
            advance["named_"+k] = int(any(t == k for _, t in direct))
            advance["panel_"+k] = int(any(t == k for _, t in upcoming))
        return dict(meetings=meeting, batches=batches, advance=advance)


def load_context(path):
    fields, rows = {}, {}
    for row in v1.lines(path):
        key = (row["id"], row["stage"], row["checkpoint"])
        check(set(row) == {"id", "stage", "checkpoint", "margin", "election"} and key not in rows, "Context")
        if not fields:
            fields = {g: sorted(row[g]) for g in ("margin", "election")}
        check(all(fields[g] == sorted(row[g]) and fields[g] for g in fields), "Column drift")
        rows[key] = tuple(tuple(row[g][k] for k in names) for g, names in fields.items())
    return fields, rows


def prepare(root, dest):
    dest.mkdir()
    def schedules(name):
        for chamber in ("senate", "house"):
            yield from table(root/chamber/name)
    agency = Agendas(table(root/"actions/inventory.tsv"), table(root/"actions/events.tsv"),
                     schedules("notices.tsv"), schedules("panels.tsv"))
    fields, context = load_context(root/"context/rows.jsonl")
    extended = {r["id"]: r["family"] for r in table(root/"inventory.tsv")}
    check(len(extended) == 74254, "Family inventory")
    labels = {(r["id"], r["stage"]): r["y"] for r in v1.lines(root/"previous/truth.jsonl")}
    families, excluded, counts, dates, checkpoints = set(), [], defaultdict(Counter), defaultdict(set), defaultdict(set)
    coverage, cache = defaultdict(Counter), {}
    with (dest/"truth.jsonl").open("x") as truth:
        for role in ("train", "test"):
            with (dest/(role+".jsonl")).open("x") as f:
                for r in v1.lines(root/"previous"/(role+".jsonl")):
                    bid, tag, cut, c = (r[k] for k in ("id", "stage", "checkpoint", "congress"))
                    fam = extended[bid]
                    ctx = context.pop((bid, tag, cut))
                    if role == "train":
                        families.add(fam)
                        group = "train"
                    else:
                        y = labels.pop((bid, tag))
                        if fam in families:
                            excluded.append(dict(id=bid, stage=tag, family=fam))
                            continue
                        group = str(c)+("-short" if tag.startswith("short_") else "")
                        truth.write(v1.encode(dict(id=bid, stage=tag, y=y, dates=sorted(agency.dates[bid])))+"\n")
                    dates[c].update(agency.dates[bid])
                    checkpoints[c].add(cut)
                    if (bid, cut) not in cache:
                        cache[bid, cut] = agency.values(bid, cut)
                    add = {**cache[bid, cut], **{g: dict(zip(fields[g], v)) for g, v in zip(fields, ctx)}}
                    check(all(isfinite(v) for d in add.values() for v in d.values()), "Bad feature")
                    counts[group][tag] += 1
                    coverage[group+"/"+tag].update({g+":"+k: int(v != 0) for g, d in add.items() for k, v in d.items()})
                    f.write(v1.encode(dict(r, extended=fam, cohort=group, add=add))+"\n")
    check(not context and not labels and len(excluded) == 24, "Row mismatch")
    for c in range(115, 120):
        other = set().union(*(dates[j] | checkpoints[j] for j in range(115, 120) if j != c))
        check(not (dates[c] | checkpoints[c]) & other, "Cross-Congress date overlap")
    v1.write(dest/"split.json", dict(counts=counts, exclusions=excluded, notice_gaps=agency.gaps,
             meeting_dates={c: sorted(days) for c, days in dates.items()},
             checkpoints={c: sorted(days) for c, days in checkpoints.items()}))
    v1.write(dest/"coverage.json", coverage)
    v1.freeze(dest)


if __name__ == "__main__":
    prepare(Path("."), Path("output/partition"))

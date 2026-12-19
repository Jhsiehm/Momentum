"""Bill-freeze-v1 research probabilities, conditional on still-open targets."""
from datetime import date, timedelta

VERSION = "bill-freeze-v1"
TARGETS = {"committee_7": 7, "advance_90": 90, "passage_90": 90}
AGES = (0, 1, 4, 8, 15, 31, 91, 181, 365)
REMAINING = (1, 8, 15, 31, 90)


def last_day(congress):
    """Last full Eastern day, excluding the January 3 transition."""
    return date(1789 + 2 * congress, 1, 2)


def endpoints(row):
    passage = row["house" if row["id"].startswith("hr") else "senate"]
    floor = min((d for d in (row["floor"], row["first"], passage) if d), default=None)
    work = row["committee"]
    advance = min((d for d in (work, floor) if d), default=None)
    return {"committee_7": work if work and (not floor or work <= floor) else None,
            "advance_90": advance, "passage_90": passage}


def open_targets(row, day):
    dates = endpoints(row)
    if any(value and value <= day.isoformat() for value in (row.get("law"), dates["passage_90"])):
        return ()
    if dates["advance_90"] and dates["advance_90"] <= day.isoformat():
        return ("passage_90",)
    return tuple(TARGETS)


def band(value, bounds):
    return max(i for i in bounds if i <= value)


def cell(target, chamber, age, remaining):
    return f"{target}/{chamber}/{band(age, AGES)}/{band(remaining, REMAINING)}"


def forecast(row, day, model):
    if model["version"] != VERSION:
        raise ValueError("Wrong model version")
    age = (day - date.fromisoformat(row["intro"])).days
    if age < 0:
        raise ValueError("Future introduction")
    end = last_day(row["congress"])
    left = (end - day).days
    eligible = open_targets(row, day) if left > 0 else ()
    chamber = "hr" if row["id"].startswith("hr") else "s"
    probabilities = dict.fromkeys(TARGETS)
    keys, horizons = {}, {}
    for target in eligible:
        keys[target] = cell(target, chamber, age, left)
        probabilities[target] = model["cells"][keys[target]]["p"]
        horizons[target] = min(end, day + timedelta(days=TARGETS[target])).isoformat()
    if "advance_90" in eligible:
        probabilities["advance_90"] = max(probabilities.values())
    return {"probabilities": probabilities, "cells": keys, "through": horizons,
            "start": (day + timedelta(days=1)).isoformat() if eligible else None,
            "reason": "no future full term day" if left <= 0 else
                      "origin passage or enactment already recorded" if not eligible else
                      "initial advancement already recorded" if len(eligible) == 1 else None}

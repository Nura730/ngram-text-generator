"""Check generated announcements against the real timetable.

A generated line can sound right and still be impossible: for example, a
07:40 ferry to a ghat that has no 07:40 departure. This module finds those.
"""
import csv
import re


def load_facts(path):
    """Read data/timetable_facts.csv into a list of dicts with lower-case keys:

    {"depart": "07:40", "to": "shimulbari", "jetty": "1", "vessel": "doyel"}
    """
    facts = []
    with open(path, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            facts.append({
                "depart": row["depart"],
                "to": row["to_ghat"].lower().replace(" ghat", ""),
                "jetty": str(row["jetty"]),
                "vessel": row["vessel"].lower().replace("mv ", ""),
            })
    return facts


TIME_RE = re.compile(r"\b(\d{2}:\d{2})\b")
DEST_RES = [re.compile(r"\b(?:to|for) ([a-z]+) ghat\b"), re.compile(r"\b([a-z]+) ghat jaane wali\b")]
JETTY_RE = re.compile(r"\bjetty (\d+)\b")
VESSEL_RE = re.compile(r"\bmv ([a-z]+)\b")


def parse_announcement(text):
    time = TIME_RE.search(text)
    jetty = JETTY_RE.search(text)
    vessel = VESSEL_RE.search(text)

    destination = None

    for pattern in DEST_RES:
        destination = pattern.search(text)
        if destination:
            break

    return {
        "time": time.group(1) if time else None,
        "to": destination.group(1) if destination else None,
        "jetty": jetty.group(1) if jetty else None,
        "vessel": vessel.group(1) if vessel else None
    }


def check_announcement(text, facts):
    claim = parse_announcement(text)

    if not claim["time"] or not claim["to"]:
        return "no_claim"

    for row in facts:
        if row["depart"] != claim["time"]:
            continue

        if row["to"] != claim["to"]:
            continue

        if claim["jetty"] and row["jetty"] != claim["jetty"]:
            continue

        if claim["vessel"] and row["vessel"] != claim["vessel"]:
            continue

        return "valid"

    return "impossible"
#!/usr/bin/env python3
"""Summarise each film's final/source-ledger.json into a short archival credit line.

Usage: python3 -I ledger_summary.py  -> prints JSON {folder: {...}}
"""
import json, os, re, collections

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FOLDERS = ["01-oracle-of-omaha", "02-warren-buffett-1", "03-annual-report", "04-oracles-moat",
           "05-unaccountability-machine", "06-buck-stops-nowhere", "07-charitable-trust",
           "08-camel-through-the-needle", "09-golden-calf", "10-unaccountability-machine-1",
           "11-empty-plate", "12-warren-buffett", "13-eulogy"]


def items(d):
    if isinstance(d, list):
        return d
    for k in ("clips", "sources"):
        v = d.get(k)
        if isinstance(v, list) and v and isinstance(v[0], dict):
            return v
    return []


def year_of(c):
    y = c.get("year")
    if isinstance(y, int):
        return y
    if isinstance(y, str):
        m = re.search(r"(18|19|20)\d\d", y)
        if m:
            return int(m.group(0))
    return None


def summarise(folder):
    d = json.load(open(os.path.join(ROOT, folder, "final", "source-ledger.json")))
    cl = [c for c in items(d) if isinstance(c, dict) and (c.get("title") or c.get("source_title"))]
    weight = collections.Counter()
    years = {}
    for c in cl:
        t = (c.get("title") or c.get("source_title")).strip()
        w = len(c.get("where_used") or c.get("used") or c.get("used_in_out") or []) or 1
        weight[t] += w
        y = year_of(c)
        if y and t not in years:
            years[t] = y
    ys = sorted(set(years.values()))
    top = [f"{t} ({years[t]})" if t in years else t for t, _ in weight.most_common(8)]
    return {"n_clips": len(cl), "n_titles": len(weight),
            "years": [ys[0], ys[-1]] if ys else None, "top": top}


if __name__ == "__main__":
    print(json.dumps({f: summarise(f) for f in FOLDERS}, indent=1))

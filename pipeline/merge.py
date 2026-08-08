"""Merge all data/raw/*.json mill records into a deduplicated data/mills.geojson.

Dedupe strategy: candidate pairs are records within ~1.5 km of each other
(grid-hash neighborhood search); a pair merges when normalized facility names
are similar enough. State-directory records win over SREF, which wins over
EPA FRS, for canonical name/type; all contributing sources are preserved.

Run from repo root:  python pipeline/merge.py
"""
import difflib
import glob
import json
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common

# lower rank = higher priority for canonical attributes
SOURCE_RANK = {"frs": 9, "sref": 5}  # everything else (state directories) = 1
GRID = 0.02  # ~2.2 km latitude cell
MERGE_DIST_M = 1500.0
NAME_SIM_THRESHOLD = 0.62

_LEGAL = re.compile(
    r"\b(inc|incorporated|llc|llp|ltd|lp|co|corp|corporation|company|companies|"
    r"enterprises|industries|holdings|group|division|div|plant|mill|facility|the|and|of)\b"
)
_NONWORD = re.compile(r"[^a-z0-9 ]+")


def norm_name(name):
    n = (name or "").lower()
    n = _NONWORD.sub(" ", n)
    n = _LEGAL.sub(" ", n)
    return " ".join(n.split())


def name_sim(a, b):
    na, nb = norm_name(a), norm_name(b)
    if not na or not nb:
        return 0.0
    if na == nb:
        return 1.0
    ta, tb = set(na.split()), set(nb.split())
    jacc = len(ta & tb) / max(1, len(ta | tb))
    seq = difflib.SequenceMatcher(None, na, nb).ratio()
    return max(jacc, seq)


def dist_m(a, b):
    dlat = (a["lat"] - b["lat"]) * 111320.0
    dlon = (a["lon"] - b["lon"]) * 111320.0 * math.cos(math.radians((a["lat"] + b["lat"]) / 2))
    return math.hypot(dlat, dlon)


def source_rank(rec):
    return SOURCE_RANK.get(rec["source"], 1)


def load_all():
    recs, nocoords = [], []
    for path in sorted(glob.glob(os.path.join(common.RAW_DIR, "*.json"))):
        with open(path, encoding="utf-8") as f:
            batch = json.load(f)
        n_bad = 0
        for r in batch:
            if r.get("lat") is not None and r.get("lon") is not None:
                recs.append(r)
            else:
                nocoords.append(r)
                n_bad += 1
        print("loaded %-22s %5d records (%d without coords)" % (os.path.basename(path), len(batch), n_bad))
    return recs, nocoords


def cluster(recs):
    """Union-find style clustering on (proximity AND name similarity)."""
    grid = {}
    for i, r in enumerate(recs):
        key = (int(r["lat"] / GRID), int(r["lon"] / GRID))
        grid.setdefault(key, []).append(i)

    parent = list(range(len(recs)))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[rb] = ra

    for (gx, gy), members in grid.items():
        neigh = []
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                neigh.extend(grid.get((gx + dx, gy + dy), []))
        for i in members:
            for j in neigh:
                if j <= i:
                    continue
                a, b = recs[i], recs[j]
                if a["source"] == b["source"]:
                    continue  # same-source records are distinct facilities
                if dist_m(a, b) > MERGE_DIST_M:
                    continue
                if name_sim(a.get("name"), b.get("name")) >= NAME_SIM_THRESHOLD:
                    union(i, j)

    groups = {}
    for i in range(len(recs)):
        groups.setdefault(find(i), []).append(i)
    return list(groups.values())


def merge_group(recs, idxs):
    members = sorted((recs[i] for i in idxs), key=source_rank)
    best = members[0]
    out = dict(best)
    # fill gaps from lower-priority members
    for m in members[1:]:
        for k in ("county", "city", "address", "naics", "status", "mill_type_raw", "url"):
            if not out.get(k) and m.get(k):
                out[k] = m[k]
        if out.get("type_class") in (None, "unknown", "other") and m.get("type_class") not in (None, "unknown"):
            out["type_class"] = m["type_class"]
    out["sources"] = sorted({m["source"] for m in members})
    out["source_ids"] = ["%s:%s" % (m["source"], m.get("source_id")) for m in members]
    out["n_sources"] = len(out["sources"])
    return out


def main():
    recs, nocoords = load_all()
    if not recs:
        print("no records found in data/raw/ -- run the fetchers first")
        return
    groups = cluster(recs)
    merged = [merge_group(recs, g) for g in groups]
    n_dupes = len(recs) - len(merged)

    features = []
    for r in sorted(merged, key=lambda x: (x.get("state") or "ZZ", x.get("name") or "")):
        props = {k: r.get(k) for k in (
            "name", "type_class", "mill_type_raw", "state", "county", "city",
            "address", "naics", "status", "n_sources")}
        props["sources"] = ",".join(r["sources"])
        if r.get("extra"):
            for k, v in r["extra"].items():
                if isinstance(v, (str, int, float)) and k not in props:
                    props[k] = v
        features.append({
            "type": "Feature",
            "geometry": {"type": "Point", "coordinates": [r["lon"], r["lat"]]},
            "properties": props,
        })

    out = os.path.join(common.ROOT, "data", "mills.geojson")
    with open(out, "w", encoding="utf-8") as f:
        json.dump({"type": "FeatureCollection", "features": features}, f, ensure_ascii=False)

    with open(os.path.join(common.ROOT, "data", "mills_nocoords.json"), "w", encoding="utf-8") as f:
        json.dump(nocoords, f, ensure_ascii=False)

    by_type, by_state, by_source = {}, {}, {}
    for r in merged:
        by_type[r.get("type_class") or "unknown"] = by_type.get(r.get("type_class") or "unknown", 0) + 1
        st = r.get("state") or "??"
        by_state[st] = by_state.get(st, 0) + 1
        for s in r["sources"]:
            by_source[s] = by_source.get(s, 0) + 1
    stats = {
        "input_records": len(recs),
        "merged_facilities": len(merged),
        "duplicates_collapsed": n_dupes,
        "no_coords": len(nocoords),
        "by_type": dict(sorted(by_type.items(), key=lambda kv: -kv[1])),
        "by_state": dict(sorted(by_state.items(), key=lambda kv: -kv[1])),
        "by_source_presence": dict(sorted(by_source.items(), key=lambda kv: -kv[1])),
    }
    with open(os.path.join(common.ROOT, "data", "merge_stats.json"), "w", encoding="utf-8") as f:
        json.dump(stats, f, indent=2)

    mb = os.path.getsize(out) / 1e6
    print("merged %d input records -> %d facilities (%d cross-source dupes collapsed, %d without coords)"
          % (len(recs), len(merged), n_dupes, len(nocoords)))
    print("wrote %s (%.1f MB) and data/merge_stats.json" % (out, mb))
    print(json.dumps(stats["by_type"], indent=2))


if __name__ == "__main__":
    main()

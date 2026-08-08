"""Snapshot USFS FACTS Timber Harvest polygons (federal land operations).

Source: USDA Forest Service Enterprise Data Warehouse (EDW)
    https://apps.fs.usda.gov/arcx/rest/services/EDW/EDW_TimberHarvest_01/MapServer
Layer 8 = "Timber Harvest (All Years)" (polygon, supports pagination + geojson).
No FeatureServer is published for this service (returns 500), so we use the
MapServer /query endpoint. Cross-checked against the USFS hub dataset page
"Timber Harvests (Feature Layer)" which points at the same EDW service.

Snapshot: COMPLETED (stage_desc = 'Accomplished') harvest polygons with
date_completed >= 2020-01-01, simplified (geometryPrecision=5,
maxAllowableOffset=0.0002 deg). Hard cap 50 MB: if exceeded, trim to
date_completed >= 2023-01-01, then drop Alaska if still over.

Run from repo root:  python pipeline/fetch_ops_federal.py
Output: data/ops/usfs_facts.geojson
"""
import datetime
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common

KEY = "usfs_facts"
SERVICE = "https://apps.fs.usda.gov/arcx/rest/services/EDW/EDW_TimberHarvest_01/MapServer"
LAYER_ID = 8
LAYER_URL = "%s/%d" % (SERVICE, LAYER_ID)

WHERE = "date_completed >= DATE '2020-01-01' AND stage_desc = 'Accomplished'"
OUT_FIELDS = ",".join([
    "facts_id", "sale_name", "activity_code", "activity_name",
    "treatment_type", "date_completed", "fy_completed", "gis_acres",
    "nbr_units_accomplished", "admin_forest_name", "admin_region_code",
    "state_abbr", "method_desc", "stage_desc",
])

HARD_CAP_MB = 50.0
MS_2023 = 1672531200000  # 2023-01-01 UTC epoch millis


def _tidy(features):
    """Convert epoch-millis dates to ISO strings, round acres."""
    for f in features:
        p = f.get("properties") or {}
        ms = p.get("date_completed")
        p["date_completed_ms"] = ms
        if isinstance(ms, (int, float)):
            p["date_completed"] = datetime.datetime.utcfromtimestamp(
                ms / 1000.0).strftime("%Y-%m-%d")
        for k in ("gis_acres", "nbr_units_accomplished"):
            if isinstance(p.get(k), float):
                p[k] = round(p[k], 2)
    return features


def _size_mb(path):
    return os.path.getsize(path) / 1e6


def main():
    print("querying %s" % LAYER_URL)
    print("where: %s" % WHERE)
    feats = common.arcgis_query_all(
        LAYER_URL, where=WHERE, out_fields=OUT_FIELDS, geojson=True,
        page=1000, geometry_precision=5, max_offset=0.0002)
    print("fetched %d features" % len(feats))
    feats = _tidy(feats)

    caveats = []
    path = common.save_geojson(KEY, feats)

    if _size_mb(path) > HARD_CAP_MB:
        before = len(feats)
        feats = [f for f in feats
                 if (f["properties"].get("date_completed_ms") or 0) >= MS_2023]
        caveats.append("over %.0f MB cap: trimmed to date_completed >= "
                       "2023-01-01 (dropped %d features)"
                       % (HARD_CAP_MB, before - len(feats)))
        path = common.save_geojson(KEY, feats)

    if _size_mb(path) > HARD_CAP_MB:
        before = len(feats)
        feats = [f for f in feats
                 if f["properties"].get("state_abbr") != "AK"]
        caveats.append("still over cap: dropped Alaska (%d features)"
                       % (before - len(feats)))
        path = common.save_geojson(KEY, feats)

    # strip the helper millis field before final publish if we re-saved;
    # otherwise strip and save once more so the shipped file is clean
    for f in feats:
        f["properties"].pop("date_completed_ms", None)
    path = common.save_geojson(KEY, feats)

    for c in caveats:
        print("CAVEAT: %s" % c)
    print("done: %s (%.1f MB)" % (path, _size_mb(path)))


if __name__ == "__main__":
    main()

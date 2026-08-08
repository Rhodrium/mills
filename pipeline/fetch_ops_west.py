"""Fetch WEST COAST active timber-harvest operation polygons.

Outputs (data/ops/):
  or_ferns.geojson  - Oregon ODF FERNS notification polygons (per-year layers 2024-2026)
  wa_fpa.geojson    - Washington DNR Forest Practices Applications, active harvest layer
  ca_thp.geojson    - CAL FIRE Timber Harvesting Plans, THP_YEAR >= 2024

Run from repo root:  python pipeline/fetch_ops_west.py
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import json

import common

MAX_MB = 40.0
PRECISION = 5
MAX_OFFSET = 0.0002  # deg, ~20 m simplification

OR_SERVICE = "https://gis.odf.oregon.gov/ags1/rest/services/Public/FERNSNotifications/MapServer"
OR_YEAR_LAYERS = [(2026, 21), (2025, 18), (2024, 15)]  # newest first; 2024 dropped if size cap hit
OR_FIELDS = ("NoapID,NoapIdentifier,WorkArea,OperationName,OperatorName,UnitName,"
             "UnitArea,ActType,LandOwners,StartDate,EndDate,SubmitDate,NoapYear")

WA_SERVICE = "https://gis.dnr.wa.gov/site2/rest/services/Public_Forest_Practices/WADNR_PUBLIC_FP_FPA/MapServer"
WA_LAYER = 4  # FPA - Active Harvest by Classification (polygons)
WA_FIELDS = ("FP_ID,HARVEST_UNIT_NO,TIMHARV_FP_TY_LABEL_NM,TIMHARV_RPT_AREA,REGION_NM,"
             "RECEIVED_DT,EFFECTIVE_DT,EXPIRATION_DT,CLASSIFICATION,DECISION,ALTERNATE_PLAN_FLG")

CA_SERVICE = "https://services1.arcgis.com/jUJYIo9tSA7EHvfZ/arcgis/rest/services/CAL_FIRE_Timber_Harvesting_Plans_All_WGS84/FeatureServer"
CA_LAYER = 0  # current THP polygons (layer 1 is historical)
CA_WHERE = "THP_YEAR >= 2024"
CA_FIELDS = ("THP_YEAR,THP_NUM,HD_NUM,COUNTY,TIMBEROWNR,LANDOWNER,SILVI_1,SILVI_CAT,"
             "UNIT,PLAN_STAT,APPROVED,COMPLETED,GIS_ACRES")


def size_mb(features):
    return len(json.dumps({"type": "FeatureCollection", "features": features},
                          ensure_ascii=False).encode("utf-8")) / 1e6


def clean(features, tag_key=None, tag_val=None):
    """Drop null-geometry features; optionally tag properties with source layer info."""
    out = []
    dropped = 0
    for f in features:
        if not f.get("geometry"):
            dropped += 1
            continue
        if tag_key:
            f.setdefault("properties", {})[tag_key] = tag_val
        out.append(f)
    if dropped:
        print("  dropped %d null-geometry features" % dropped)
    return out


def fetch_oregon():
    print("--- Oregon FERNS notification polygons")
    feats = []
    years_kept = []
    for year, lyr in OR_YEAR_LAYERS:
        url = "%s/%d" % (OR_SERVICE, lyr)
        print("  layer %d (polygons %d)..." % (lyr, year))
        batch = common.arcgis_query_all(
            url, where="1=1", out_fields=OR_FIELDS, page=1000,
            geometry_precision=PRECISION, max_offset=MAX_OFFSET)
        batch = clean(batch, "src_layer_year", year)
        print("  %d features for %d" % (len(batch), year))
        candidate = feats + batch
        mb = size_mb(candidate)
        print("  running size: %.1f MB" % mb)
        if mb > MAX_MB and feats:
            print("  SIZE CAP: excluding year %d to stay under %.0f MB" % (year, MAX_MB))
            break
        feats = candidate
        years_kept.append(year)
    common.save_geojson("or_ferns", feats)
    return len(feats), sorted(years_kept)


def fetch_washington():
    print("--- Washington DNR FPA active harvest polygons")
    url = "%s/%d" % (WA_SERVICE, WA_LAYER)
    feats = common.arcgis_query_all(
        url, where="1=1", out_fields=WA_FIELDS, page=1000,
        geometry_precision=PRECISION, max_offset=MAX_OFFSET)
    feats = clean(feats)
    mb = size_mb(feats)
    print("  %d features, %.1f MB" % (len(feats), mb))
    common.save_geojson("wa_fpa", feats)
    return len(feats)


def fetch_california():
    print("--- CAL FIRE THP polygons (%s)" % CA_WHERE)
    url = "%s/%d" % (CA_SERVICE, CA_LAYER)
    feats = common.arcgis_query_all(
        url, where=CA_WHERE, out_fields=CA_FIELDS, page=2000,
        geometry_precision=PRECISION, max_offset=MAX_OFFSET)
    feats = clean(feats)
    mb = size_mb(feats)
    print("  %d features, %.1f MB" % (len(feats), mb))
    common.save_geojson("ca_thp", feats)
    return len(feats)


def main():
    n_or, or_years = fetch_oregon()
    n_wa = fetch_washington()
    n_ca = fetch_california()
    print("DONE  OR=%d (years %s)  WA=%d  CA=%d" % (n_or, or_years, n_wa, n_ca))


if __name__ == "__main__":
    main()

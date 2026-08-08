"""Fetch mill / wood-industry directories from SOUTHEASTERN state GIS services.

Sources (all public ArcGIS FeatureServers, probed 2026-08):
  ga_gfc  Georgia Forestry Commission - Primary Wood Using Industries (~193)
  al_afc  Alabama Forestry Commission - Forest Industry Directory (~494)
  tx_tfs  Texas A&M Forest Service - Forest Products Industries ViewOnly (~368)
  sc_scfc South Carolina Forestry Commission - PrimaryMills_SC_view (~91)
  ms_mfc  Mississippi Forestry Commission - Forest Industry Directory (~307)
  la_lsu  LSU-hosted "Location of Mills" for Louisiana (~65; not an LDAF service,
          provenance is an LSU account, but it is the only public LA FeatureServer found)

Checked but nothing public found: North Carolina (NCFS publishes its wood-using
industry directory as a non-GIS database), Virginia DOF (gis.dof.virginia.gov not
reachable, no mills FeatureServer in their AGO org), Florida (only a UF research
compilation of multi-state mills with mixed 1970-2021 vintages; skipped).

Output: data/raw/states_se.json
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common


def geom_lonlat(feat):
    """Extract (lon, lat) from a GeoJSON point feature; (None, None) if absent."""
    g = feat.get("geometry") or {}
    c = g.get("coordinates") or []
    if len(c) >= 2:
        return c[0], c[1]
    return None, None


def clean(v):
    if v is None:
        return None
    s = str(v).strip()
    return s or None


# ---------------------------------------------------------------- Georgia

GA_URL = ("https://services2.arcgis.com/iXA1dC6ldRMKRwra/arcgis/rest/services/"
          "Primary_Wood_Using_Industries_of_Georgia__Public_View/FeatureServer/0")


def fetch_ga():
    feats = common.arcgis_query_all(GA_URL)
    recs = []
    for f in feats:
        p = f.get("properties") or {}
        lon, lat = geom_lonlat(f)
        if lat is None:
            lat, lon = p.get("Latitude"), p.get("Longitude")
        products = "; ".join(x for x in
                             (clean(p.get("Product1")), clean(p.get("Product2")),
                              clean(p.get("Product3"))) if x)
        recs.append(common.make_record(
            source="ga_gfc",
            source_id=p.get("OBJECTID"),
            name=p.get("MillName"),
            lat=lat, lon=lon,
            state=clean(p.get("State")) or "GA",
            mill_type=clean(p.get("Mill_Type")) or clean(p.get("Product1")),
            county=clean(p.get("County")),
            city=clean(p.get("City")),
            address=clean(p.get("AddressPhysical")),
            url=clean(p.get("Web")),
            extra={"products": products or None,
                   "species": clean(p.get("Species")),
                   "mill_size": clean(p.get("Mill_Size"))},
        ))
    return recs


# ---------------------------------------------------------------- Alabama

AL_URL = ("https://gis.forestry.alabama.gov/arcgis/rest/services/"
          "AFCEnterprise/ForestIndustryDirectory/FeatureServer/0")


def fetch_al():
    feats = common.arcgis_query_all(AL_URL)
    recs = []
    for f in feats:
        p = f.get("properties") or {}
        lon, lat = geom_lonlat(f)
        recs.append(common.make_record(
            source="al_afc",
            source_id=p.get("OBJECTID"),
            name=p.get("Company"),
            lat=lat, lon=lon,
            state="AL",
            mill_type=clean(p.get("IndSectors")) or clean(p.get("IndGroup")),
            county=clean(p.get("County")),
            city=clean(p.get("City")),
            address=clean(p.get("Address")),
            url=clean(p.get("Website")),
            extra={"products": clean(p.get("Products")),
                   "primary_secondary": clean(p.get("PriSec")),
                   "industry_group": clean(p.get("IndGroup")),
                   "wood_type": clean(p.get("WoodType"))},
        ))
    return recs


# ---------------------------------------------------------------- Texas

TX_URL = ("https://services5.arcgis.com/ELI1iJkCzTIagHkp/arcgis/rest/services/"
          "Forest_Products_Industries_ViewOnly/FeatureServer/0")


def fetch_tx():
    feats = common.arcgis_query_all(TX_URL)
    recs = []
    for f in feats:
        p = f.get("properties") or {}
        lon, lat = geom_lonlat(f)
        if lat is None:
            lat, lon = p.get("Lat"), p.get("Lon")
        recs.append(common.make_record(
            source="tx_tfs",
            source_id=p.get("FID") or p.get("Id"),
            name=p.get("Company"),
            lat=lat, lon=lon,
            state="TX",
            mill_type=clean(p.get("SpecificIndustryType")) or clean(p.get("MainIndustryType")),
            county=clean(p.get("County")),
            city=clean(p.get("City")),
            address=clean(p.get("Address")),
            status=clean(p.get("Status")),
            url=clean(p.get("Homepage")),
            extra={"main_industry_type": clean(p.get("MainIndustryType")),
                   "sawmill_type": clean(p.get("SawMillType")),
                   "products": clean(p.get("Products")),
                   "species": clean(p.get("Species"))},
        ))
    return recs


# ---------------------------------------------------------------- South Carolina

SC_URL = ("https://services9.arcgis.com/MvVEDRWecTZBD2xl/arcgis/rest/services/"
          "PrimaryMills_SC_view/FeatureServer/0")

# Expansion of SCFC primary-mill type codes (best-effort, from map legend usage).
SC_TYPES = {
    "BE": "Bioenergy",
    "ChipMill": "Chip Mill",
    "LEY": "Log Export Yard",
    "PP": "Post & Pole",
    "PSM": "Portable Sawmill",
    "Portable": "Portable Sawmill",
    "PulpPaper": "Pulp & Paper",
    "SawL": "Sawmill (Large)",
    "SawM": "Sawmill (Medium)",
    "SawS": "Sawmill (Small)",
    "ShavMulch": "Shavings / Mulch",
    "VP": "Veneer / Plywood",
}


def fetch_sc():
    feats = common.arcgis_query_all(SC_URL)
    recs = []
    for f in feats:
        p = f.get("properties") or {}
        lon, lat = geom_lonlat(f)
        code = clean(p.get("Type"))
        expanded = SC_TYPES.get(code)
        mill_type = ("%s - %s" % (code, expanded)) if expanded else code
        recs.append(common.make_record(
            source="sc_scfc",
            source_id=p.get("OBJECTID"),
            name=p.get("Name"),
            lat=lat, lon=lon,
            state="SC",
            mill_type=mill_type,
            county=clean(p.get("County")),
            city=clean(p.get("City")),
            address=clean(p.get("Address")) or clean(p.get("Location")),
            url=clean(p.get("Web")),
            extra={"type_code": code, "species": clean(p.get("Species"))},
        ))
    return recs


# ---------------------------------------------------------------- Mississippi

MS_URL = ("https://services5.arcgis.com/hE6urTTXj32LRUqx/arcgis/rest/services/"
          "Mississippi_Forest_Industry_Directory_view/FeatureServer/0")


def fetch_ms():
    feats = common.arcgis_query_all(MS_URL)
    recs = []
    fixed = 0
    for f in feats:
        p = f.get("properties") or {}
        x, y = geom_lonlat(f)
        lon, lat = x, y
        # Some MS geometries are stored swapped and sign-flipped: (x=lat, y=|lon|).
        if x is not None and y is not None:
            if not (-92.0 <= x <= -88.0 and 30.0 <= y <= 35.1):
                if 30.0 <= x <= 35.1 and 88.0 <= y <= 92.0:
                    lat, lon = x, -y
                    fixed += 1
        recs.append(common.make_record(
            source="ms_mfc",
            source_id=p.get("FID"),
            name=p.get("company_na"),
            lat=lat, lon=lon,
            state=clean(p.get("state")) or "MS",
            mill_type=clean(p.get("mill_Type")),
            county=clean(p.get("county")),
            city=clean(p.get("city")),
            address=clean(p.get("address")),
            extra={"species": clean(p.get("species"))},
        ))
    print("ms_mfc: repaired %d swapped-coordinate geometries" % fixed)
    return recs


# ---------------------------------------------------------------- Louisiana

LA_URL = ("https://services2.arcgis.com/njxlOVQKvDzk10uN/arcgis/rest/services/"
          "Location_of_Mills/FeatureServer/0")


def fetch_la():
    feats = common.arcgis_query_all(LA_URL)
    recs = []
    for f in feats:
        p = f.get("properties") or {}
        lon, lat = geom_lonlat(f)
        if lat is None:
            lat, lon = p.get("Lat"), p.get("Lon")
        recs.append(common.make_record(
            source="la_lsu",
            source_id=p.get("FID"),
            name=p.get("Company"),
            lat=lat, lon=lon,
            state="LA",
            mill_type=clean(p.get("Types")),
            county=clean(p.get("Parish")),
            address=clean(p.get("Address")),
        ))
    return recs


# ---------------------------------------------------------------- main

def main():
    all_records = []
    counts = {}
    failures = []

    fetchers = [
        ("ga_gfc", fetch_ga),
        ("al_afc", fetch_al),
        ("tx_tfs", fetch_tx),
        ("sc_scfc", fetch_sc),
        ("ms_mfc", fetch_ms),
        ("la_lsu", fetch_la),
    ]
    for key, fn in fetchers:
        try:
            recs = fn()
            counts[key] = len(recs)
            all_records.extend(recs)
            print("%s: %d records" % (key, len(recs)))
        except Exception as e:
            failures.append("%s: %s" % (key, e))
            print("%s: FAILED - %s" % (key, e))

    if "ga_gfc" not in counts:
        print("FATAL: confirmed source ga_gfc failed; not writing output")
        sys.exit(1)

    common.save_records("states_se", all_records)
    print("per-source counts: %s" % counts)
    no_coords = sum(1 for r in all_records if r["lat"] is None)
    print("records without usable coordinates: %d" % no_coords)
    if failures:
        print("failures: %s" % "; ".join(failures))
        sys.exit(2)


if __name__ == "__main__":
    main()

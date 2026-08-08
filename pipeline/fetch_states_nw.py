"""Fetch mill / wood-industry directories from NORTHERN and WESTERN state GIS services.

Sources (all ArcGIS Online hosted feature layers, queried as GeoJSON):
  mi_dnr    Michigan DNR primary wood producing mills
            (behind Web Experience item 4a0251c99db743e4ad3d55a667a60bb3
             -> web map 0db78aa07dee4908b4418fac151e0f0e -> MillData20250214)
  co_usfs   Colorado forest products facilities (USFS Region 2)
            (item ac8b8544841d47b38b75ac78cc3656d4)
  wi_dnr    Wisconsin DNR primary forest product mills
            (behind Web Experience item 694744e6a55d4474a5c70b3a90b98db8
             -> web map 16791114486743d2b6db033e1f7f4304)
  mt_dnrc   Montana DNRC active mills
  wy_usfs   Wyoming forest products facilities (USFS Region 2)
  sd_usfs   South Dakota forest products facilities (USFS Region 2, has TOT_MCF)
  nm_usfs   New Mexico forest products facilities (USFS Region 2)
  usfs_r4   USFS Region 4 timber purchaser sawmills (ID/UT/NV/WY/OR, has MMBF/yr)
  id_uidaho University of Idaho Extension forest products industry stakeholders
            (mills plus loggers/truckers; state's only public wood-industry layer found)

Output: data/raw/states_nw.json (one combined save_records call).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common

MI_URL = "https://services3.arcgis.com/Jdnp1TjADvSDxMAX/arcgis/rest/services/MillData20250214/FeatureServer/0"
CO_URL = "https://services1.arcgis.com/gGHDlz6USftL5Pau/arcgis/rest/services/CO_ForestProducts_Mills/FeatureServer/0"
WI_URL = "https://services5.arcgis.com/Ul9AyFFeFTjf08DW/arcgis/rest/services/Primary_Forest_Product_Mills/FeatureServer/0"
MT_URL = "https://services2.arcgis.com/DRQySz3VhPgOv7Bo/arcgis/rest/services/Active_Mills/FeatureServer/0"
WY_URL = "https://services1.arcgis.com/gGHDlz6USftL5Pau/arcgis/rest/services/Wyoming_Timber_Infrastructure/FeatureServer/0"
SD_URL = "https://services1.arcgis.com/gGHDlz6USftL5Pau/arcgis/rest/services/South_Dakota_Timber_Infrastructure/FeatureServer/0"
NM_URL = "https://services1.arcgis.com/gGHDlz6USftL5Pau/arcgis/rest/services/NM_TimberMills/FeatureServer/0"
R4_URL = "https://services1.arcgis.com/gGHDlz6USftL5Pau/arcgis/rest/services/R04_TimberPurchaserSawmill_01/FeatureServer/0"
ID_URL = "https://services.arcgis.com/WLhB60Nqwp4NnHz3/arcgis/rest/services/ID_Forest_Products_Industry_Stakeholders/FeatureServer/10"


def _clean(v):
    """None for empty / placeholder strings."""
    if v is None:
        return None
    s = str(v).strip()
    if not s or s.lower() in ("not available", "n/a", "na", "none", "null"):
        return None
    return v


def _extra(d):
    """Drop empty values from an extra dict; None if nothing left."""
    out = {k: v for k, v in d.items() if _clean(v) is not None}
    return out or None


def _coords(props, feat, lat_key=None, lon_key=None):
    """Prefer explicit lat/lon attribute fields, else GeoJSON point geometry."""
    lat = props.get(lat_key) if lat_key else None
    lon = props.get(lon_key) if lon_key else None
    try:
        if lat is not None and lon is not None and float(lat) != 0 and float(lon) != 0:
            return float(lat), float(lon)
    except (TypeError, ValueError):
        pass
    geom = feat.get("geometry") or {}
    if geom.get("type") == "Point" and geom.get("coordinates"):
        x, y = geom["coordinates"][0], geom["coordinates"][1]
        return y, x
    return None, None


def fetch_mi():
    feats = common.arcgis_query_all(MI_URL)
    recs = []
    for f in feats:
        p = f.get("properties", {})
        lat, lon = _coords(p, f, "LATITUDE", "LONGITUDE")
        addr = " ".join(str(_clean(p.get(k)) or "") for k in ("Address", "Address_Line_2")).strip() or None
        recs.append(common.make_record(
            "mi_dnr", p.get("ObjectId") or f.get("id"), p.get("Mill_Name"), lat, lon,
            state=_clean(p.get("State")) or "MI",
            mill_type=_clean(p.get("Mill_Type")),
            county=_clean(p.get("County")), city=_clean(p.get("City")), address=addr,
            url=_clean(p.get("Website")),
            extra=_extra({
                "industry_type": p.get("Industry_Type"),
                "species_group": p.get("Species_Group"),
                "product_1": p.get("Product_1"),
                "product_2": p.get("Product_2"),
                "map_label": p.get("Map_Label"),
                "phone": p.get("Phone"),
                "zip": p.get("Zip"),
            })))
    return recs


def fetch_co():
    feats = common.arcgis_query_all(CO_URL)
    recs = []
    for f in feats:
        p = f.get("properties", {})
        lat, lon = _coords(p, f, "Latitude", "Longitude")
        recs.append(common.make_record(
            "co_usfs", p.get("FID") or f.get("id"), p.get("Facilname"), lat, lon,
            state="CO", county=_clean(p.get("CountyName")),
            extra=_extra({"size_category_mcf": p.get("SizeCatego")})))
    return recs


def fetch_wi():
    feats = common.arcgis_query_all(WI_URL)
    recs = []
    for f in feats:
        p = f.get("properties", {})
        lat, lon = _coords(p, f, "Latitude", "Longitude")
        recs.append(common.make_record(
            "wi_dnr", p.get("OBJECTID") or f.get("id"), p.get("Firm"), lat, lon,
            state=_clean(p.get("State")) or "WI",
            mill_type=_clean(p.get("User_Type")),
            county=_clean(p.get("County")), city=_clean(p.get("City")),
            address=_clean(p.get("Address")), url=_clean(p.get("Website")),
            extra=_extra({
                "annual_production": p.get("Annual_Production"),
                "services_provided": p.get("Services_Provided"),
                "species_processed": p.get("Species_Processed"),
                "products_processed": p.get("Products_Processed"),
                "products_sold": p.get("Products_Sold"),
                "phone": p.get("Phone"),
                "zip": p.get("Zip"),
            })))
    return recs


def fetch_mt():
    feats = common.arcgis_query_all(MT_URL)
    recs = []
    for f in feats:
        p = f.get("properties", {})
        lat, lon = _coords(p, f, "Latitude", "Longitude")
        recs.append(common.make_record(
            "mt_dnrc", p.get("facilityco") or p.get("FID") or f.get("id"),
            p.get("facilname"), lat, lon,
            state="MT", mill_type=_clean(p.get("milltypeDe")),
            county=_clean(p.get("CountyName")), status=_clean(p.get("Status")),
            extra=_extra({
                "size_category_mcf": p.get("SizeCatego"),
                "survey_year": p.get("Year"),
                "milltype_code": p.get("milltype"),
            })))
    return recs


def fetch_wy():
    feats = common.arcgis_query_all(WY_URL)
    recs = []
    for f in feats:
        p = f.get("properties", {})
        lat, lon = _coords(p, f, "Latitude", "Longitude")
        recs.append(common.make_record(
            "wy_usfs", p.get("facilityco") or p.get("FID") or f.get("id"),
            p.get("facilname"), lat, lon,
            state="WY", mill_type=_clean(p.get("milltypeDe")),
            county=_clean(p.get("CountyName")), city=_clean(p.get("facilcity")),
            address=_clean(p.get("faciladdre")), status=_clean(p.get("Status")),
            extra=_extra({
                "size_category_mcf": p.get("SizeCatego"),
                "resource_area": p.get("Resource_1"),
                "milltype_code": p.get("milltype"),
                "zip": p.get("facilzip"),
            })))
    return recs


def fetch_sd():
    feats = common.arcgis_query_all(SD_URL)
    recs = []
    for f in feats:
        p = f.get("properties", {})
        lat, lon = _coords(p, f, "MILL_LAT", "MILL_LON")
        recs.append(common.make_record(
            "sd_usfs", p.get("MILL_NBR") or p.get("FID") or f.get("id"),
            p.get("MILL_NAME"), lat, lon,
            state="SD", mill_type=_clean(p.get("MEANING")),
            city=_clean(p.get("MILL_CITY")), address=_clean(p.get("MILL_STREE")),
            status=_clean(p.get("MILL_STA_1")),
            extra=_extra({
                "tot_mcf": p.get("TOT_MCF"),
                "survey_year": p.get("SURVEY_YEA"),
                "milltype_code": p.get("MILL_TYPE_"),
                "phone": p.get("MILL_PHONE"),
                "notes": p.get("NOTES1"),
                "zip": p.get("MILL_ZIP_C"),
            })))
    return recs


def fetch_nm():
    feats = common.arcgis_query_all(NM_URL)
    recs = []
    for f in feats:
        p = f.get("properties", {})
        lat, lon = _coords(p, f, "Latitude", "Longitude")
        recs.append(common.make_record(
            "nm_usfs", p.get("FID") or f.get("id"), p.get("Name"), lat, lon,
            state="NM", mill_type=_clean(p.get("Industry")),
            extra=_extra({"map_number": p.get("MapNumber")})))
    return recs


def fetch_r4():
    feats = common.arcgis_query_all(R4_URL)
    recs = []
    for f in feats:
        p = f.get("properties", {})
        lat, lon = _coords(p, f, "LAT", "LONG_")
        recs.append(common.make_record(
            "usfs_r4", p.get("OBJECTID") or f.get("id"), p.get("PURCHASER"), lat, lon,
            state=_clean(p.get("STATE")), city=_clean(p.get("CITY")),
            address=_clean(p.get("ADDRESS")), url=_clean(p.get("URL")),
            extra=_extra({
                "est_mill_prod_mmbf_yr": p.get("ESTMILLPRODMMBF_YR"),
                "prod_category": p.get("PRODCATEGORY"),
                "product_code": p.get("PRODUCT"),
                "in_sawmill_db": p.get("SAWMILLDB"),
                "national_forest": p.get("FOREST"),
            })))
    return recs


def fetch_id():
    feats = common.arcgis_query_all(ID_URL)
    recs = []
    for f in feats:
        p = f.get("properties", {})
        lat, lon = _coords(p, f)  # no lat/lon attributes; use geometry
        mtype = _clean(p.get("Manufacturing_Type")) or _clean(p.get("Services_Offered"))
        services = "; ".join(
            str(p.get(k)).strip() for k in
            ("Services_Offered", "Additional_Services_Offered", "Additional_Services_Offered_2")
            if _clean(p.get(k)) is not None) or None
        recs.append(common.make_record(
            "id_uidaho", p.get("OBJECTID") or f.get("id"), p.get("Company"), lat, lon,
            state="ID", mill_type=mtype,
            county=_clean(p.get("County")), city=_clean(p.get("City")),
            url=_clean(p.get("Website")),
            extra=_extra({
                "services_offered": services,
                "product_type": p.get("Product_Type"),
                "phone": p.get("Phone_Number"),
            })))
    return recs


SOURCES = [
    # (label, fetch_fn, required)
    ("mi_dnr", fetch_mi, True),
    ("co_usfs", fetch_co, True),
    ("wi_dnr", fetch_wi, True),
    ("mt_dnrc", fetch_mt, False),
    ("wy_usfs", fetch_wy, False),
    ("sd_usfs", fetch_sd, False),
    ("nm_usfs", fetch_nm, False),
    ("usfs_r4", fetch_r4, False),
    ("id_uidaho", fetch_id, False),
]


def main():
    all_records = []
    failures = []
    for label, fn, required in SOURCES:
        try:
            recs = fn()
            no_coord = sum(1 for r in recs if r["lat"] is None)
            print("%-10s %4d records (%d without coordinates)" % (label, len(recs), no_coord))
            all_records.extend(recs)
        except Exception as e:
            if required:
                raise
            failures.append(label)
            print("%-10s FAILED (optional source skipped): %s" % (label, e))
    common.save_records("states_nw", all_records)
    if failures:
        print("optional sources failed: %s" % ", ".join(failures))


if __name__ == "__main__":
    main()

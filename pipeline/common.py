"""Shared helpers for mill / timber-operations data fetchers.

Conventions:
- Fetchers live in pipeline/fetch_<key>.py and are run from the repo root:
      python pipeline/fetch_<key>.py
- Mill fetchers normalize every facility via make_record() and write a JSON
  array to data/raw/<key>.json via save_records().
- Operations (harvest) fetchers write GeoJSON FeatureCollections to
  data/ops/<key>.geojson via save_geojson().
- Python 3.13 stdlib only (urllib) -- no third-party packages.
"""
import json
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_DIR = os.path.join(ROOT, "data", "raw")
OPS_DIR = os.path.join(ROOT, "data", "ops")

UA = {"User-Agent": "mills-map/0.1 (personal research project)"}


def http_get(url, params=None, retries=4, timeout=90, sleep=1.5):
    """GET with retries; returns raw bytes. params are urlencoded onto the URL."""
    if params:
        url = url + ("&" if "?" in url else "?") + urllib.parse.urlencode(params)
    last = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read()
        except Exception as e:
            last = e
            time.sleep(sleep * (attempt + 1))
    raise RuntimeError("GET failed after %d tries: %s :: %s" % (retries, url, last))


def http_get_json(url, params=None, **kw):
    return json.loads(http_get(url, params, **kw).decode("utf-8", "replace"))


def arcgis_query_all(layer_url, where="1=1", out_fields="*", geojson=True,
                     page=1000, geometry_precision=5, max_offset=None, extra=None):
    """Page through an ArcGIS FeatureServer/MapServer layer /query endpoint.

    Returns a list of features (GeoJSON features when geojson=True, else esriJSON).
    Note: very old MapServers may not support resultOffset paging; fall back to
    OBJECTID range queries in your fetcher if you hit that.
    """
    feats = []
    offset = 0
    while True:
        params = {
            "where": where, "outFields": out_fields,
            "f": "geojson" if geojson else "json",
            "resultOffset": offset, "resultRecordCount": page,
            "outSR": 4326, "geometryPrecision": geometry_precision,
            "returnGeometry": "true",
        }
        if max_offset is not None:
            params["maxAllowableOffset"] = max_offset
        if extra:
            params.update(extra)
        js = http_get_json(layer_url.rstrip("/") + "/query", params)
        if "error" in js:
            raise RuntimeError("ArcGIS error at %s: %s" % (layer_url, js["error"]))
        batch = js.get("features", [])
        feats.extend(batch)
        exceeded = js.get("exceededTransferLimit") or (js.get("properties") or {}).get("exceededTransferLimit")
        if not batch or (len(batch) < page and not exceeded):
            break
        offset += len(batch)
        time.sleep(0.25)
    return feats


# ---------------------------------------------------------------- mill records

TYPE_CLASSES = [
    "sawmill", "panel_veneer", "pulp_paper", "chip", "pellet_bioenergy",
    "post_pole", "firewood", "secondary", "other", "unknown",
]


def _has(t, *words):
    return any(re.search(r"\b" + w + r"\b", t) for w in words)


def classify_type(raw_type=None, naics=None, name=None):
    """Map a free-text mill type / NAICS / facility name to one of TYPE_CLASSES."""
    t = " ".join(str(x) for x in (raw_type, name) if x).lower()
    n = str(naics or "")
    if n.startswith("321113") or "chip-n-saw" in t or "sawmill" in t or "saw mill" in t:
        return "sawmill"
    if n.startswith("32121") or _has(t, "veneer", "plywood", "osb", "panel", "clt", "lvl", "glulam") \
            or "oriented strand" in t or "composite" in t or "engineered" in t or "mass timber" in t or "laminat" in t:
        return "panel_veneer"
    if n.startswith("3221") or _has(t, "pulp", "paper", "paperboard", "kraft", "tissue", "containerboard"):
        return "pulp_paper"
    if n.startswith("321114") or "preserv" in t or "treated" in t or "treating" in t or _has(t, "post", "pole", "poles", "posts", "piling", "pilings"):
        return "post_pole"
    if _has(t, "pellet", "pellets", "briquette", "biomass", "bioenergy") or "wood energy" in t or "cogen" in t:
        return "pellet_bioenergy"
    if _has(t, "chip", "chips", "chipping"):
        return "chip"
    if "firewood" in t or "fire wood" in t:
        return "firewood"
    if n[:5] in ("32191", "32192", "32199") or _has(t, "millwork", "flooring", "truss", "cabinet", "pallet", "pallets", "mulch", "shaving", "shavings", "furniture", "moulding", "molding"):
        return "secondary"
    if _has(t, "lumber", "saw", "sawing", "stud") and "treat" not in t:
        return "sawmill"
    if t.strip() or n:
        return "other"
    return "unknown"


_STATES = {
    "alabama": "AL", "alaska": "AK", "arizona": "AZ", "arkansas": "AR", "california": "CA",
    "colorado": "CO", "connecticut": "CT", "delaware": "DE", "florida": "FL", "georgia": "GA",
    "hawaii": "HI", "idaho": "ID", "illinois": "IL", "indiana": "IN", "iowa": "IA",
    "kansas": "KS", "kentucky": "KY", "louisiana": "LA", "maine": "ME", "maryland": "MD",
    "massachusetts": "MA", "michigan": "MI", "minnesota": "MN", "mississippi": "MS",
    "missouri": "MO", "montana": "MT", "nebraska": "NE", "nevada": "NV",
    "new hampshire": "NH", "new jersey": "NJ", "new mexico": "NM", "new york": "NY",
    "north carolina": "NC", "north dakota": "ND", "ohio": "OH", "oklahoma": "OK",
    "oregon": "OR", "pennsylvania": "PA", "rhode island": "RI", "south carolina": "SC",
    "south dakota": "SD", "tennessee": "TN", "texas": "TX", "utah": "UT", "vermont": "VT",
    "virginia": "VA", "washington": "WA", "west virginia": "WV", "wisconsin": "WI", "wyoming": "WY",
}


def to_state_code(s):
    if not s:
        return None
    s = str(s).strip()
    if len(s) == 2 and s.isalpha():
        return s.upper()
    return _STATES.get(s.lower())


def make_record(source, source_id, name, lat, lon, state=None, mill_type=None,
                naics=None, county=None, city=None, address=None, status=None,
                url=None, extra=None):
    """Normalize one facility. lat/lon must be WGS84; invalid coords become None."""
    try:
        lat = round(float(lat), 6)
        lon = round(float(lon), 6)
        if not (17.0 <= lat <= 72.0 and -180.0 <= lon <= -64.0):
            lat = lon = None
    except (TypeError, ValueError):
        lat = lon = None
    rec = {
        "source": source,
        "source_id": str(source_id) if source_id is not None else None,
        "name": (str(name).strip() or None) if name else None,
        "lat": lat, "lon": lon,
        "state": to_state_code(state),
        "county": (str(county).strip() or None) if county else None,
        "city": (str(city).strip() or None) if city else None,
        "address": (str(address).strip() or None) if address else None,
        "mill_type_raw": (str(mill_type).strip() or None) if mill_type else None,
        "naics": str(naics) if naics else None,
        "type_class": classify_type(mill_type, naics, name),
        "status": (str(status).strip() or None) if status else None,
        "url": url,
    }
    if extra:
        rec["extra"] = extra
    return rec


def save_records(key, records):
    os.makedirs(RAW_DIR, exist_ok=True)
    path = os.path.join(RAW_DIR, key + ".json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(records, f, ensure_ascii=False)
    print("%s: wrote %d records -> %s" % (key, len(records), path))
    return path


def save_geojson(key, features, out_dir=None):
    out_dir = out_dir or OPS_DIR
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, key + ".geojson")
    fc = {"type": "FeatureCollection", "features": features}
    with open(path, "w", encoding="utf-8") as f:
        json.dump(fc, f, ensure_ascii=False)
    mb = os.path.getsize(path) / 1e6
    print("%s: wrote %d features (%.1f MB) -> %s" % (key, len(features), mb, path))
    return path

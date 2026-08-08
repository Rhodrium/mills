"""Build the analysis grid: harvest activity + forest baseline + mill distances.

Grid: 0.2 deg cells over CONUS. Per cell:
  - forest acres circa 2020 (Hansen treecover2000 >=30%, minus 2001-19 loss)
  - satellite-detected loss acres 2020+ (Hansen lossyear), also per year
  - permitted harvest acres (OR FERNS harvest-type + WA FPA + CA THP)
  - federal accomplished harvest acres (USFS FACTS)
  - distance (mi) to nearest sawlog consumer (sawmill/panel) and nearest
    pulpwood consumer (pulp/paper, chip, pellet)

Usage (run with the project venv python from the repo root):
  .venv/Scripts/python pipeline/build_grid.py --vectors
  .venv/Scripts/python pipeline/build_grid.py --granule 40N_090W [--keep]
  .venv/Scripts/python pipeline/build_grid.py --finalize
  .venv/Scripts/python pipeline/build_grid.py --list       (show granule status)

Each granule tally is cached in data/analysis/hansen_<granule>.json, so
granules can run in parallel processes and re-runs are cheap.
"""
import argparse
import json
import math
import os
import sys
import time
import urllib.request

import numpy as np
import tifffile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common

ANALYSIS_DIR = os.path.join(common.ROOT, "data", "analysis")
HANSEN_DIR = os.path.join(common.ROOT, "data", "raw", "hansen")

# ------------------------------------------------------------------ grid def
LON0, LAT0, STEP, NX, NY = -125.5, 24.0, 0.2, 295, 128  # to -66.5E, 49.6N

GRANULES = [
    "50N_130W", "50N_120W", "50N_110W", "50N_100W", "50N_090W", "50N_080W", "50N_070W",
    "40N_130W", "40N_120W", "40N_110W", "40N_100W", "40N_090W", "40N_080W",
    "30N_100W", "30N_090W",
]
BASE_CANDIDATES = ["GFC-2025-v1.13", "GFC-2024-v1.12"]
PX = 0.00025           # Hansen pixel size, degrees
GSIZE = 40000          # granule width/height in pixels
BLOCK = 2000           # rows per processing block
FOREST_TC = 30         # treecover2000 % threshold
ACRE_M2 = 4046.8564224

SAWLOG_CLASSES = {"sawmill", "panel_veneer"}
PULP_CLASSES = {"pulp_paper", "chip", "pellet_bioenergy"}

OR_HARVEST_KEYWORDS = ("harvest", "clearcut", "thinning", "selective", "salvage", "overstory")


def cell_id(lon, lat):
    ix = int((lon - LON0) / STEP)
    iy = int((lat - LAT0) / STEP)
    if 0 <= ix < NX and 0 <= iy < NY:
        return iy * NX + ix
    return None


# ------------------------------------------------------------- hansen layer

def hansen_base():
    """Pick the newest GFC release that exists (cached in version.txt)."""
    os.makedirs(HANSEN_DIR, exist_ok=True)
    vfile = os.path.join(HANSEN_DIR, "version.txt")
    if os.path.exists(vfile):
        return open(vfile).read().strip()
    for base in BASE_CANDIDATES:
        url = ("https://storage.googleapis.com/earthenginepartners-hansen/"
               f"{base}/Hansen_{base}_lossyear_40N_090W.tif")
        try:
            req = urllib.request.Request(url, headers={**common.UA, "Range": "bytes=0-0"})
            with urllib.request.urlopen(req, timeout=30):
                pass
            with open(vfile, "w") as f:
                f.write(base)
            print("using Hansen release:", base)
            return base
        except Exception:
            continue
    raise RuntimeError("no Hansen release reachable")


def download(url, dest):
    if os.path.exists(dest) and os.path.getsize(dest) > 10 * 1024 * 1024:
        print("  cached:", os.path.basename(dest))
        return dest
    print("  downloading:", url.rsplit("/", 1)[-1])
    t0 = time.time()
    req = urllib.request.Request(url, headers=common.UA)
    with urllib.request.urlopen(req, timeout=1800) as r, open(dest + ".part", "wb") as f:
        while True:
            chunk = r.read(1 << 22)
            if not chunk:
                break
            f.write(chunk)
    os.replace(dest + ".part", dest)
    print("  done: %.0f MB in %.0fs" % (os.path.getsize(dest) / 1e6, time.time() - t0))
    return dest


def process_granule(name, keep=False):
    out = os.path.join(ANALYSIS_DIR, f"hansen_{name}.json")
    if os.path.exists(out):
        print(name, "already tallied")
        return
    os.makedirs(ANALYSIS_DIR, exist_ok=True)
    base = hansen_base()
    lat_n = int(name[:2]) * (1 if name[2] == "N" else -1)
    lon_w = int(name[4:7]) * (-1 if name[7] == "W" else 1)
    urls = {
        layer: ("https://storage.googleapis.com/earthenginepartners-hansen/"
                f"{base}/Hansen_{base}_{layer}_{name}.tif")
        for layer in ("lossyear", "treecover2000")
    }
    paths = {layer: download(u, os.path.join(HANSEN_DIR, f"{layer}_{name}.tif"))
             for layer, u in urls.items()}

    print("  reading rasters...")
    loss = tifffile.imread(paths["lossyear"])
    tc = tifffile.imread(paths["treecover2000"])
    assert loss.shape == tc.shape == (GSIZE, GSIZE), (loss.shape, tc.shape)

    # column -> grid ix (constant per column)
    lon_cols = lon_w + (np.arange(GSIZE) + 0.5) * PX
    ixcol = np.floor((lon_cols - LON0) / STEP).astype(np.int32)
    col_ok = (ixcol >= 0) & (ixcol < NX)
    ixcol = np.clip(ixcol, 0, NX - 1)

    ncells = NX * NY
    forest = np.zeros(ncells)            # forest acres circa 2020
    loss_yr = np.zeros((6, ncells))      # 2020..2025 loss acres

    t0 = time.time()
    for r0 in range(0, GSIZE, BLOCK):
        r1 = min(r0 + BLOCK, GSIZE)
        lat_rows = lat_n - (np.arange(r0, r1) + 0.5) * PX
        iyrow = np.floor((lat_rows - LAT0) / STEP).astype(np.int32)
        row_ok = (iyrow >= 0) & (iyrow < NY)
        if not row_ok.any():
            continue
        iyrow = np.clip(iyrow, 0, NY - 1)
        px_acres = (111320.0 * PX) ** 2 * np.cos(np.radians(lat_rows)) / ACRE_M2

        cid = iyrow[:, None] * NX + ixcol[None, :]
        ok = row_ok[:, None] & col_ok[None, :]
        w = np.broadcast_to(px_acres[:, None], cid.shape)

        lb = loss[r0:r1]
        tb = tc[r0:r1]
        fmask = ok & (tb >= FOREST_TC) & ((lb == 0) | (lb >= 20))
        forest += np.bincount(cid[fmask], weights=w[fmask], minlength=ncells)
        for k in range(6):
            m = ok & (lb == 20 + k)
            if m.any():
                loss_yr[k] += np.bincount(cid[m], weights=w[m], minlength=ncells)
    print("  tallied in %.0fs" % (time.time() - t0))

    del loss, tc
    cells = {}
    nz = np.nonzero(forest + loss_yr.sum(axis=0))[0]
    for c in nz:
        cells[int(c)] = [round(float(forest[c]), 1)] + [round(float(loss_yr[k, c]), 1) for k in range(6)]
    with open(out, "w") as f:
        json.dump({"granule": name, "base": base, "cells": cells}, f)
    print("  wrote %s (%d cells)" % (out, len(cells)))

    if not keep:
        for p in paths.values():
            try:
                os.remove(p)
            except OSError:
                pass


# ------------------------------------------------------------- vector layer

def ring_area_acres(ring):
    """Approximate geodesic area of a lon/lat ring via equirectangular shoelace."""
    if len(ring) < 3:
        return 0.0
    lat0 = math.radians(sum(p[1] for p in ring) / len(ring))
    kx = 111320.0 * math.cos(lat0)
    ky = 110540.0
    a = 0.0
    for i in range(len(ring) - 1):
        x1, y1 = ring[i][0] * kx, ring[i][1] * ky
        x2, y2 = ring[i + 1][0] * kx, ring[i + 1][1] * ky
        a += x1 * y2 - x2 * y1
    return abs(a) / 2.0 / ACRE_M2


def feature_centroid(geom):
    if geom is None:
        return None
    if geom["type"] == "Polygon":
        ring = geom["coordinates"][0]
    elif geom["type"] == "MultiPolygon":
        ring = max((r[0] for r in geom["coordinates"]), key=len)
    else:
        return None
    if not ring:
        return None
    lon = sum(p[0] for p in ring) / len(ring)
    lat = sum(p[1] for p in ring) / len(ring)
    return lon, lat


def feature_acres(props, geom, field):
    try:
        a = float(props.get(field))
        if 0 < a < 100000:
            return a
    except (TypeError, ValueError):
        pass
    if geom and geom["type"] == "Polygon":
        return ring_area_acres(geom["coordinates"][0])
    if geom and geom["type"] == "MultiPolygon":
        return sum(ring_area_acres(r[0]) for r in geom["coordinates"])
    return 0.0


def tally_vectors():
    sources = [
        ("or_ferns.geojson", "permits", "UnitArea",
         lambda p: any(k in str(p.get("ActType", "")).lower() for k in OR_HARVEST_KEYWORDS)),
        ("wa_fpa.geojson", "permits", "TIMHARV_RPT_AREA", lambda p: True),
        ("ca_thp.geojson", "permits", "GIS_ACRES", lambda p: True),
        ("usfs_facts.geojson", "facts", "gis_acres", lambda p: True),
    ]
    permits = {}
    facts = {}
    for fname, group, field, want in sources:
        path = os.path.join(common.OPS_DIR, fname)
        if not os.path.exists(path):
            print("missing, skipping:", fname)
            continue
        with open(path, encoding="utf-8") as f:
            fc = json.load(f)
        n, acres_sum = 0, 0.0
        target = permits if group == "permits" else facts
        for feat in fc["features"]:
            p = feat.get("properties") or {}
            if not want(p):
                continue
            c = feature_centroid(feat.get("geometry"))
            if not c:
                continue
            cid = cell_id(*c)
            if cid is None:
                continue
            a = feature_acres(p, feat.get("geometry"), field)
            target[cid] = target.get(cid, 0.0) + a
            n += 1
            acres_sum += a
        print("%-22s %6d features -> %.0f acres" % (fname, n, acres_sum))
    os.makedirs(ANALYSIS_DIR, exist_ok=True)
    with open(os.path.join(ANALYSIS_DIR, "vector_tally.json"), "w") as f:
        json.dump({"permits": permits, "facts": facts}, f)
    print("wrote vector_tally.json (%d permit cells, %d facts cells)" % (len(permits), len(facts)))


# ----------------------------------------------------------------- finalize

def load_us_states():
    cache = os.path.join(common.RAW_DIR, "us_states.json")
    if not os.path.exists(cache):
        url = "https://raw.githubusercontent.com/PublicaMundi/MappingAPI/master/data/geojson/us-states.json"
        print("downloading US state boundaries for masking...")
        data = common.http_get(url)
        open(cache, "wb").write(data)
    return json.load(open(cache, encoding="utf-8"))


def us_mask(lons, lats):
    """Ray-casting point-in-US test for cell centroids (numpy, per state ring)."""
    fc = load_us_states()
    inside = np.zeros(len(lons), dtype=bool)
    for feat in fc["features"]:
        g = feat["geometry"]
        polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        for poly in polys:
            ring = np.asarray(poly[0])
            rx, ry = ring[:, 0], ring[:, 1]
            todo = ~inside
            if not todo.any():
                return inside
            px, py = lons[todo], lats[todo]
            x1, y1 = rx[:-1][:, None], ry[:-1][:, None]
            x2, y2 = rx[1:][:, None], ry[1:][:, None]
            cond = ((y1 <= py) & (y2 > py)) | ((y2 <= py) & (y1 > py))
            with np.errstate(divide="ignore", invalid="ignore"):
                xint = x1 + (py - y1) * (x2 - x1) / (y2 - y1)
            crossings = (cond & (xint > px)).sum(axis=0)
            inside[np.nonzero(todo)[0][crossings % 2 == 1]] = True
    return inside


def mill_distance_miles(cell_lons, cell_lats, mill_lons, mill_lats):
    if len(mill_lons) == 0:
        return np.full(len(cell_lons), 999.0)
    out = np.empty(len(cell_lons))
    mlon = np.radians(np.asarray(mill_lons))
    mlat = np.radians(np.asarray(mill_lats))
    for i0 in range(0, len(cell_lons), 2000):
        i1 = min(i0 + 2000, len(cell_lons))
        clon = np.radians(cell_lons[i0:i1])[:, None]
        clat = np.radians(cell_lats[i0:i1])[:, None]
        x = (mlon[None, :] - clon) * np.cos((clat + mlat[None, :]) / 2)
        y = mlat[None, :] - clat
        out[i0:i1] = np.sqrt(x * x + y * y).min(axis=1) * 3958.8
    return out


def finalize():
    forest = np.zeros(NX * NY)
    loss_yr = np.zeros((6, NX * NY))
    n_gran = 0
    for name in GRANULES:
        path = os.path.join(ANALYSIS_DIR, f"hansen_{name}.json")
        if not os.path.exists(path):
            print("WARNING: missing tally", name)
            continue
        n_gran += 1
        for cid, vals in json.load(open(path))["cells"].items():
            c = int(cid)
            forest[c] += vals[0]
            for k in range(6):
                loss_yr[k, c] += vals[1 + k]
    vt = {"permits": {}, "facts": {}}
    vpath = os.path.join(ANALYSIS_DIR, "vector_tally.json")
    if os.path.exists(vpath):
        vt = json.load(open(vpath))
    permits = np.zeros(NX * NY)
    facts = np.zeros(NX * NY)
    for cid, a in vt["permits"].items():
        permits[int(cid)] = a
    for cid, a in vt["facts"].items():
        facts[int(cid)] = a

    years_used = [2020 + k for k in range(6) if loss_yr[k].sum() > 1000]
    n_years = len(years_used)
    loss_total = loss_yr.sum(axis=0)
    print("granules merged:", n_gran, "| loss years with data:", years_used)

    keep = (forest >= 2000) | (permits > 0) | (facts > 0) | (loss_total > 100)
    ids = np.nonzero(keep)[0]
    iy, ix = ids // NX, ids % NX
    lons = LON0 + (ix + 0.5) * STEP
    lats = LAT0 + (iy + 0.5) * STEP

    print("masking %d candidate cells to US boundaries..." % len(ids))
    m = us_mask(lons, lats)
    ids, ix, iy, lons, lats = ids[m], ix[m], iy[m], lons[m], lats[m]
    print("kept %d US cells" % len(ids))

    mills = json.load(open(os.path.join(common.ROOT, "data", "mills.geojson"), encoding="utf-8"))
    saw_pts = [[], []]
    pulp_pts = [[], []]
    for f in mills["features"]:
        cl = f["properties"].get("type_class")
        lon, lat = f["geometry"]["coordinates"]
        if cl in SAWLOG_CLASSES:
            saw_pts[0].append(lon)
            saw_pts[1].append(lat)
        elif cl in PULP_CLASSES:
            pulp_pts[0].append(lon)
            pulp_pts[1].append(lat)
    ds = mill_distance_miles(lons, lats, *saw_pts)
    dp = mill_distance_miles(lons, lats, *pulp_pts)
    print("distance stats: saw median %.0f mi, pulp median %.0f mi" % (np.median(ds), np.median(dp)))

    features = []
    for j, c in enumerate(ids):
        x0, y0 = LON0 + ix[j] * STEP, LAT0 + iy[j] * STEP
        fa = forest[c]
        la = loss_total[c]
        intensity = round(la / n_years / fa * 100, 2) if fa >= 2000 and n_years else None
        props = {
            "fa": int(fa), "la": int(la), "iy": intensity,
            "pa": int(permits[c]), "xa": int(facts[c]),
            "ds": int(round(ds[j])), "dp": int(round(dp[j])),
        }
        ring = [[x0, y0], [x0 + STEP, y0], [x0 + STEP, y0 + STEP], [x0, y0 + STEP], [x0, y0]]
        ring = [[round(p[0], 3), round(p[1], 3)] for p in ring]
        features.append({"type": "Feature",
                         "geometry": {"type": "Polygon", "coordinates": [ring]},
                         "properties": props})

    out = os.path.join(ANALYSIS_DIR, "activity_grid.geojson")
    with open(out, "w", encoding="utf-8") as f:
        json.dump({"type": "FeatureCollection", "features": features}, f)
    stats = {
        "cells": len(features),
        "granules_merged": n_gran,
        "loss_years": years_used,
        "national_forest_acres": int(forest[ids].sum()),
        "national_loss_acres_per_yr": int(loss_total[ids].sum() / max(n_years, 1)),
        "permit_acres": int(permits.sum()),
        "facts_acres": int(facts.sum()),
    }
    with open(os.path.join(ANALYSIS_DIR, "grid_stats.json"), "w") as f:
        json.dump(stats, f, indent=2)
    print("wrote %s (%.1f MB, %d cells)" % (out, os.path.getsize(out) / 1e6, len(features)))
    print(json.dumps(stats, indent=2))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--vectors", action="store_true")
    ap.add_argument("--granule")
    ap.add_argument("--keep", action="store_true")
    ap.add_argument("--finalize", action="store_true")
    ap.add_argument("--list", action="store_true")
    args = ap.parse_args()
    if args.list:
        for g in GRANULES:
            done = os.path.exists(os.path.join(ANALYSIS_DIR, f"hansen_{g}.json"))
            print(("DONE " if done else "todo ") + g)
        return
    if args.vectors:
        tally_vectors()
    if args.granule:
        if args.granule not in GRANULES:
            raise SystemExit("unknown granule; one of: " + ", ".join(GRANULES))
        process_granule(args.granule, keep=args.keep)
    if args.finalize:
        finalize()


if __name__ == "__main__":
    main()

"""National mill backbone from EPA facility data (FRS registry IDs via ECHO).

Probed API options in order:
  (a) EPA FRS REST (ordspub.epa.gov/ords/frs_public2/frs_rest_services.get_facilities):
      reachable, but rejects national NAICS-only queries -- it requires
      state_abbr PLUS one of facility_name/city/county/zip/pgm_sys_id, so a
      50-state x 11-NAICS crawl is not supported. Not usable here.
  (b) ECHO web services (echodata.epa.gov): get_facilities with p_ncs=<NAICS>
      returns a QueryID; get_download streams the full result set as CSV in
      one request. WORKS -- used below.
  (c) Envirofacts efservice: works (frs.frs_naics etc.) but needs multi-table
      joins to assemble name/address/coords; kept as fallback only.

Output: data/raw/frs.json -- one record per FRS registry ID, deduped across
NAICS queries, with all NAICS codes kept in extra['naics_all'].
"""
import csv
import io
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common

ECHO_BASE = "https://echodata.epa.gov/echo/echo_rest_services"

# Target NAICS, in priority order used to pick the "primary" wood-relevant
# code when a facility carries several (pulp/paper mills first: they are the
# most specific/major classification, then panels/veneer, preservation, saw).
TARGET_NAICS = [
    "322110", "322121", "322122", "322130",           # pulp & paper mills
    "321211", "321212", "321213", "321214", "321219", # veneer/plywood/EWP
    "321114",                                          # wood preservation
    "321113",                                          # sawmills
]

# Columns requested from get_download (ECHO qcolumns ColumnIDs):
#  6 RegistryID, 1 FacName, 2 FacStreet, 3 FacCity, 4 FacState, 5 FacZip,
#  7 FacCounty, 16 FacNAICSCodes, 17 FacLat, 18 FacLong, 95 FacActiveFlag,
#  137 DfrUrl
QCOLUMNS = "6,1,2,3,4,5,7,16,17,18,95,137"


def patient_get(url, params, as_json=False):
    """ECHO rate-limits bursts with HTTP 429; retry with long waits."""
    for i, wait in enumerate((0, 45, 90, 180)):
        if wait:
            print("  retrying after %ds (rate limit/backoff)..." % wait)
            time.sleep(wait)
        try:
            if as_json:
                return common.http_get_json(url, params, retries=1)
            return common.http_get(url, params, retries=1)
        except RuntimeError as e:
            last = e
    raise last


def fetch_naics(code):
    """Run one ECHO facility query for a NAICS code; return (rows, query_rows)."""
    js = patient_get(
        ECHO_BASE + ".get_facilities",
        {"output": "JSON", "p_ncs": code, "responseset": "1"}, as_json=True)
    res = js.get("Results", {})
    if "Error" in res:
        raise RuntimeError("ECHO error for NAICS %s: %s" % (code, res["Error"]))
    qid = res.get("QueryID")
    query_rows = int(res.get("QueryRows") or 0)
    if not qid or query_rows == 0:
        return [], query_rows
    time.sleep(2.0)
    raw = patient_get(
        ECHO_BASE + ".get_download",
        {"output": "CSV", "qid": qid, "qcolumns": QCOLUMNS})
    text = raw.decode("utf-8-sig", "replace")
    rows = list(csv.DictReader(io.StringIO(text)))
    return rows, query_rows


def clean_url(u):
    if not u:
        return None
    u = u.replace(" ", "")
    return u if u.startswith("http") else None


def main():
    facilities = {}   # registry_id -> merged dict
    per_naics_query = {}
    per_naics_rows = {}

    for code in TARGET_NAICS:
        rows, query_rows = fetch_naics(code)
        per_naics_query[code] = query_rows
        per_naics_rows[code] = len(rows)
        print("NAICS %s: QueryRows=%d downloaded=%d" % (code, query_rows, len(rows)))
        if query_rows != len(rows):
            print("  WARNING: downloaded row count differs from QueryRows")
        for r in rows:
            rid = (r.get("RegistryID") or "").strip()
            if not rid:
                continue
            codes = set((r.get("FacNAICSCodes") or "").replace(",", " ").split())
            codes.add(code)
            f = facilities.get(rid)
            if f is None:
                facilities[rid] = {
                    "row": r,
                    "naics_all": codes,
                    "matched": [code],
                }
            else:
                f["naics_all"].update(codes)
                if code not in f["matched"]:
                    f["matched"].append(code)
                # prefer a row that has coordinates if the stored one lacks them
                if not (f["row"].get("FacLat") or "").strip() and (r.get("FacLat") or "").strip():
                    f["row"] = r
        time.sleep(4.0)

    records = []
    no_coords = 0
    for rid, f in facilities.items():
        r = f["row"]
        # primary = highest-priority target code among this facility's codes
        primary = None
        for code in TARGET_NAICS:
            if code in f["naics_all"]:
                primary = code
                break
        if primary is None:  # should not happen; fall back to first match
            primary = f["matched"][0]
        active = (r.get("FacActiveFlag") or "").strip()
        status = {"Y": "active", "N": "inactive"}.get(active) or None
        rec = common.make_record(
            source="frs",
            source_id=rid,
            name=r.get("FacName"),
            lat=r.get("FacLat"),
            lon=r.get("FacLong"),
            state=r.get("FacState"),
            naics=primary,
            county=r.get("FacCounty"),
            city=r.get("FacCity"),
            address=r.get("FacStreet"),
            status=status,
            url=clean_url(r.get("DfrUrl")),
            extra={
                "naics_all": sorted(f["naics_all"]),
                "naics_matched": f["matched"],
                "zip": (r.get("FacZip") or "").strip() or None,
                "active_flag": active or None,
            },
        )
        if rec["lat"] is None:
            no_coords += 1
        records.append(rec)

    records.sort(key=lambda x: x["source_id"])
    common.save_records("frs", records)

    summary = {
        "unique_facilities": len(records),
        "no_coords": no_coords,
        "per_naics_query_rows": per_naics_query,
        "per_naics_downloaded": per_naics_rows,
    }
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()

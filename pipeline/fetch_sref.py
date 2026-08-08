"""Fetch the Primary Forest Products Network mill directory (US South).

Source: https://primary.forestproductslocator.org (Southern Group of State
Foresters / SREF). The site is a Plone CMS whose mill-map page calls a JSON
backend (see mill-map.js):

    POST/GET /searchMills.json
        params: SearchableText, getState, getCounty, getSpecies, getMillType
        -> {"mills": [{title, url, lat, long, add, city, state, county,
                       zip, type, marker}, ...]}
    POST/GET /getMillStates.json / /getMillCounties.json /
             /getMillSpecies.json / /getMillTypes.json  (filter option lists)

An empty query returns the entire directory in one response (~1900 mills,
~0.5 MB). Wood type is not embedded per record, so we make two extra
filtered queries (getSpecies=Hardwood / Softwood) and tag each mill with the
species set(s) it appears in.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import time

import common

BASE = "https://primary.forestproductslocator.org"
SEARCH = BASE + "/searchMills.json"

EMPTY_QUERY = {
    "SearchableText": "",
    "getState": "",
    "getCounty": "",
    "getSpecies": "",
    "getMillType": "",
}


def fetch_mills(species=""):
    params = dict(EMPTY_QUERY)
    params["getSpecies"] = species
    js = common.http_get_json(SEARCH, params)
    return js.get("mills", [])


def slug_of(url):
    if not url:
        return None
    return url.rstrip("/").rsplit("/", 1)[-1] or None


def main():
    print("fetching all mills ...")
    mills = fetch_mills()
    print("  got %d mills" % len(mills))

    # Wood type: query the two species filters and tag membership.
    species_sets = {}
    for sp in ("Hardwood", "Softwood"):
        time.sleep(1.0)
        print("fetching %s subset ..." % sp.lower())
        subset = fetch_mills(species=sp)
        species_sets[sp] = set(m.get("url") for m in subset if m.get("url"))
        print("  got %d mills" % len(subset))

    records = []
    no_coords = 0
    for m in mills:
        url = m.get("url")

        wood = [sp for sp in ("Hardwood", "Softwood")
                if url and url in species_sets[sp]]
        wood_type = "; ".join(wood) if wood else None

        # county comes back like "MS_Calhoun" -> "Calhoun"
        county = m.get("county") or None
        if county and "_" in county:
            county = county.split("_", 1)[1].replace("_", " ") or None

        # address is a list of lines
        add = m.get("add")
        if isinstance(add, list):
            address = ", ".join(a.strip() for a in add if a and str(a).strip())
        else:
            address = add
        address = address or None

        # type strings sometimes carry a dangling " & " (multi-type mills)
        mill_type = (m.get("type") or "").strip()
        if mill_type.endswith("&"):
            mill_type = mill_type[:-1].strip()
        if mill_type.lower() == "none":
            mill_type = ""

        extra = {"zip": (m.get("zip") or "").strip() or None,
                 "marker": m.get("marker") or None,
                 "wood_type": wood_type,
                 "mill_type_verbatim": m.get("type") or None}
        extra = {k: v for k, v in extra.items() if v is not None}

        rec = common.make_record(
            source="sref",
            source_id=slug_of(url),
            name=m.get("title"),
            lat=m.get("lat"),
            lon=m.get("long"),
            state=m.get("state"),
            mill_type=mill_type or None,
            county=county,
            city=(m.get("city") or "").strip() or None,
            address=address,
            url=url,
            extra=extra or None,
        )
        if rec["lat"] is None:
            no_coords += 1
        records.append(rec)

    print("records without coordinates: %d" % no_coords)
    tagged = sum(1 for r in records if r.get("extra", {}).get("wood_type"))
    print("records with wood_type tag: %d" % tagged)
    common.save_records("sref", records)


if __name__ == "__main__":
    main()

/* US Mills & Timber Operations — map app.
 * Serve the repo root (python -m http.server 8123) and open /web/.
 * Reads: /data/mills.geojson, /web/ops_layers_*.json, /data/ops/*.geojson (lazy).
 */
"use strict";

const DARK = window.matchMedia("(prefers-color-scheme: dark)").matches;
window.matchMedia("(prefers-color-scheme: dark)").addEventListener("change", () => location.reload());

/* Categorical slots (dataviz reference palette, fixed order; residuals = neutral). */
const SERIES = {
  sawmill:          { label: "Sawmill",                 light: "#2a78d6", dark: "#3987e5" },
  pulp_paper:       { label: "Pulp & paper",            light: "#eb6834", dark: "#d95926" },
  panel_veneer:     { label: "Panel / veneer / EWP",    light: "#1baf7a", dark: "#199e70" },
  pellet_bioenergy: { label: "Pellet / bioenergy",      light: "#eda100", dark: "#c98500" },
  chip:             { label: "Chip mill",               light: "#e87ba4", dark: "#d55181" },
  post_pole:        { label: "Post / pole / treating",  light: "#4a3aa7", dark: "#9085e9" },
  other:            { label: "Other / unclassified",    light: "#898781", dark: "#898781" },
};
const FOLD_TO_OTHER = new Set(["secondary", "firewood", "unknown", "other", null, undefined, ""]);

/* Harvest-activity polygons: sequential green ramp by year (recency = magnitude). */
const OPS_STEPS = [
  { label: "pre-2022", color: "#9fd49f", lt: 2022 },
  { label: "2022–23", color: "#4db34d", lt: 2024 },
  { label: "2024", color: "#1f9a1f", lt: 2025 },
  { label: "2025+", color: "#006e00", lt: Infinity },
];
const OPS_NODATE = "#898781";
const OPS_LINE = DARK ? "#3fae3f" : "#004d00";

/* Ordered candidates for extracting a year from each ops layer's properties. */
const DATE_FIELDS = {
  or_ferns: ["StartDate", "src_layer_year", "NoapYear"],
  wa_fpa_active: ["RECEIVED_DT", "APPROVED"],
  ca_thp: ["THP_YEAR", "APPROVED"],
  usfs_facts: ["date_completed", "fy_completed"],
};
const DATEISH_KEY = /(date|_dt$|approved|received|start|end|expir|completed)/i;

const seriesColor = k => (DARK ? SERIES[k].dark : SERIES[k].light);
const foldClass = c => (SERIES[c] && c !== "other" ? c : "other");

const BASEMAPS = {
  streets: {
    tiles: DARK
      ? "https://basemaps.cartocdn.com/dark_all/{z}/{x}/{y}.png"
      : "https://basemaps.cartocdn.com/light_all/{z}/{x}/{y}.png",
    attribution: "&copy; OpenStreetMap contributors &copy; CARTO",
  },
  satellite: {
    tiles: "https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",
    attribution: "Imagery &copy; Esri, Maxar, Earthstar Geographics, and the GIS User Community",
  },
};
let basemap = localStorage.getItem("basemap") || "streets";
if (!BASEMAPS[basemap]) basemap = "streets";

const map = new maplibregl.Map({
  container: "map",
  style: {
    version: 8,
    glyphs: "https://demotiles.maplibre.org/font/{fontstack}/{range}.pbf",
    sources: {
      streets: { type: "raster", tiles: [BASEMAPS.streets.tiles], tileSize: 256, attribution: BASEMAPS.streets.attribution },
      satellite: { type: "raster", tiles: [BASEMAPS.satellite.tiles], tileSize: 256, attribution: BASEMAPS.satellite.attribution },
    },
    layers: [
      { id: "base-streets", type: "raster", source: "streets", layout: { visibility: basemap === "streets" ? "visible" : "none" } },
      { id: "base-satellite", type: "raster", source: "satellite", layout: { visibility: basemap === "satellite" ? "visible" : "none" } },
    ],
  },
  bounds: [[-125.5, 24.0], [-66.5, 49.5]],
  fitBoundsOptions: { padding: 20 },
});
map.addControl(new maplibregl.NavigationControl({ showCompass: false }), "bottom-right");

let allMills = null;            // full FeatureCollection
const enabledTypes = new Set(Object.keys(SERIES));
const opsState = {};            // id -> {cfg, loaded, loading, visible, range}

map.on("load", async () => {
  wireBasemapControl();
  await loadMills();
  await loadOpsConfigs();
});

/* --------------------------------------------------------------- basemap */

function wireBasemapControl() {
  for (const radio of document.querySelectorAll('input[name="basemap"]')) {
    radio.checked = radio.value === basemap;
    radio.addEventListener("change", () => setBasemap(radio.value));
  }
}

function setBasemap(name) {
  basemap = name;
  localStorage.setItem("basemap", name);
  map.setLayoutProperty("base-streets", "visibility", name === "streets" ? "visible" : "none");
  map.setLayoutProperty("base-satellite", "visibility", name === "satellite" ? "visible" : "none");
}

/* ------------------------------------------------------------------ mills */

async function loadMills() {
  let fc;
  try {
    const r = await fetch("../data/mills.geojson");
    if (!r.ok) throw new Error(r.status);
    fc = await r.json();
  } catch (e) {
    document.getElementById("totals").innerHTML =
      '<span class="err">data/mills.geojson could not be loaded — is the server running from the repo root?</span>';
    return;
  }
  for (const f of fc.features) f.properties.type_class = foldClass(f.properties.type_class);
  allMills = fc;

  map.addSource("mills", {
    type: "geojson", data: fc,
    cluster: true, clusterRadius: 42, clusterMaxZoom: 9,
  });
  map.addLayer({
    id: "clusters", type: "circle", source: "mills", filter: ["has", "point_count"],
    paint: {
      "circle-color": DARK ? "#383835" : "#e1e0d9",
      "circle-stroke-color": "#898781",
      "circle-stroke-width": 1,
      "circle-radius": ["interpolate", ["linear"], ["get", "point_count"], 2, 11, 50, 18, 400, 28],
      "circle-opacity": 0.92,
    },
  });
  map.addLayer({
    id: "cluster-count", type: "symbol", source: "mills", filter: ["has", "point_count"],
    layout: { "text-field": "{point_count_abbreviated}", "text-size": 11, "text-font": ["Noto Sans Regular"] },
    paint: { "text-color": DARK ? "#ffffff" : "#0b0b0b" },
  });
  map.addLayer({
    id: "mill-points", type: "circle", source: "mills", filter: ["!", ["has", "point_count"]],
    paint: {
      "circle-color": ["match", ["get", "type_class"],
        ...Object.keys(SERIES).flatMap(k => [k, seriesColor(k)]),
        seriesColor("other")],
      "circle-radius": ["interpolate", ["linear"], ["zoom"], 4, 3, 8, 5, 12, 7],
      "circle-stroke-color": DARK ? "#1a1a19" : "#fcfcfb",
      "circle-stroke-width": 1.4,
    },
  });

  map.on("click", "clusters", async e => {
    const f = e.features[0];
    const zoom = await map.getSource("mills").getClusterExpansionZoom(f.properties.cluster_id);
    map.easeTo({ center: f.geometry.coordinates, zoom });
  });
  map.on("click", "mill-points", e => millPopup(e.features[0], e.lngLat));
  for (const id of ["clusters", "mill-points"]) {
    map.on("mouseenter", id, () => (map.getCanvas().style.cursor = "pointer"));
    map.on("mouseleave", id, () => (map.getCanvas().style.cursor = ""));
  }

  buildMillToggles();
  refreshTotals();
}

function millPopup(f, lngLat) {
  const p = f.properties;
  const cls = foldClass(p.type_class);
  const kv = [];
  if (p.mill_type_raw && p.mill_type_raw !== "None") kv.push(["Type", p.mill_type_raw]);
  const loc = [p.address, p.city, p.state].filter(x => x && x !== "None").join(", ");
  if (loc) kv.push(["Location", loc]);
  else if (p.county) kv.push(["County", p.county + (p.state ? ", " + p.state : "")]);
  if (p.naics && p.naics !== "None") kv.push(["NAICS", p.naics]);
  if (p.status && p.status !== "None") kv.push(["Status", p.status]);
  if (p.sources) kv.push(["Sources", p.sources]);
  new maplibregl.Popup({ closeButton: false, maxWidth: "320px" })
    .setLngLat(lngLat)
    .setHTML(
      `<div class="pop-name">${esc(p.name || "(unnamed)")}</div>` +
      `<div class="pop-type"><span class="swatch" style="background:${seriesColor(cls)}"></span>${SERIES[cls].label}</div>` +
      `<div class="pop-kv">${kv.map(([k, v]) => `<b>${k}:</b> ${esc(String(v))}`).join("<br>")}</div>`
    )
    .addTo(map);
}

function buildMillToggles() {
  const counts = {};
  for (const f of allMills.features) {
    const c = f.properties.type_class;
    counts[c] = (counts[c] || 0) + 1;
  }
  const box = document.getElementById("mill-toggles");
  if (!box) return;
  box.innerHTML = "";
  for (const key of Object.keys(SERIES)) {
    const row = document.createElement("label");
    row.className = "row";
    row.innerHTML =
      `<input type="checkbox" checked data-type="${key}">` +
      `<span class="swatch" style="background:${seriesColor(key)}"></span>` +
      `<span>${SERIES[key].label}</span><span class="count">${(counts[key] || 0).toLocaleString()}</span>`;
    row.querySelector("input").addEventListener("change", ev => {
      ev.target.checked ? enabledTypes.add(key) : enabledTypes.delete(key);
      applyMillFilter();
    });
    box.appendChild(row);
  }
}

function applyMillFilter() {
  const filtered = enabledTypes.size === Object.keys(SERIES).length
    ? allMills
    : { type: "FeatureCollection", features: allMills.features.filter(f => enabledTypes.has(f.properties.type_class)) };
  map.getSource("mills").setData(filtered);
  refreshTotals(filtered.features.length);
}

async function refreshTotals(shown) {
  if (!document.getElementById("totals")) return;
  const total = allMills ? allMills.features.length : 0;
  let extra = "";
  try {
    const r = await fetch("../data/merge_stats.json");
    if (r.ok) {
      const s = await r.json();
      extra = ` &middot; ${s.duplicates_collapsed.toLocaleString()} cross-source dupes collapsed` +
              (s.no_coords ? ` &middot; ${s.no_coords.toLocaleString()} awaiting geocoding` : "");
    }
  } catch (e) { /* stats are optional */ }
  document.getElementById("totals").innerHTML =
    `<b>${(shown ?? total).toLocaleString()}</b> of <b>${total.toLocaleString()}</b> facilities shown${extra}`;
}

/* -------------------------------------------------------------------- ops */

const LOSS_COLOR = "#e34948"; // GFW loss raster reads red; swatch matches

async function loadOpsConfigs() {
  const cfgs = [];
  for (const path of ["ops_layers_west.json", "ops_layers_federal.json", "ops_layers_satellite.json"]) {
    try {
      const r = await fetch(path);
      if (r.ok) cfgs.push(...await r.json());
    } catch (e) { /* config optional until its fetcher has run */ }
  }
  const box = document.getElementById("ops-toggles");
  if (box) box.innerHTML = cfgs.length ? "" : '<div class="err" style="color:var(--muted)">No operations layers configured yet.</div>';
  for (const cfg of cfgs) {
    opsState[cfg.id] = { cfg, loaded: false, loading: false, visible: false, range: null };
    if (!box) continue;
    const sw = cfg.type === "raster" ? LOSS_COLOR : OPS_STEPS[2].color;
    const row = document.createElement("label");
    row.className = "row";
    row.innerHTML =
      `<input type="checkbox" data-ops="${cfg.id}">` +
      `<span class="swatch poly" style="background:${sw}55;border-color:${sw}"></span>` +
      `<span class="ops-label">${esc(cfg.title)}</span><span class="spin" id="ops-status-${cfg.id}"></span>`;
    row.querySelector("input").addEventListener("change", ev => toggleOps(cfg.id, ev.target.checked));
    box.appendChild(row);
  }
}

/* Pull a calendar year out of a feature's properties: 4-digit years, ArcGIS
 * epoch-milliseconds, or ISO date strings, tried in the layer's field order. */
function extractYear(props, candidates) {
  for (const k of candidates) {
    const v = props[k];
    if (v === null || v === undefined || v === "") continue;
    const num = Number(v);
    if (Number.isFinite(num)) {
      if (num >= 1980 && num <= 2035) return Math.trunc(num);
      if (num > 1e11 && num < 1e13) return new Date(num).getUTCFullYear();
      continue;
    }
    const m = /^(\d{4})-\d{2}/.exec(String(v));
    if (m) {
      const y = Number(m[1]);
      if (y >= 1980 && y <= 2035) return y;
    }
  }
  return null;
}

function annotateYears(fc, cfg) {
  const candidates = (DATE_FIELDS[cfg.id] || [])
    .concat(cfg.year_field ? [cfg.year_field] : [])
    .concat(Object.keys(fc.features[0]?.properties || {}).filter(k => DATEISH_KEY.test(k)));
  let min = Infinity, max = -Infinity, dated = 0;
  for (const f of fc.features) {
    const y = extractYear(f.properties, candidates);
    if (y !== null) {
      f.properties._year = y;
      if (y < min) min = y;
      if (y > max) max = y;
      dated++;
    }
  }
  return dated ? { min, max, dated, total: fc.features.length } : null;
}

const opsFillColor = ["case",
  ["==", ["typeof", ["get", "_year"]], "number"],
  ["step", ["get", "_year"],
    OPS_STEPS[0].color, OPS_STEPS[0].lt,
    OPS_STEPS[1].color, OPS_STEPS[1].lt,
    OPS_STEPS[2].color, OPS_STEPS[2].lt,
    OPS_STEPS[3].color],
  OPS_NODATE];

async function toggleOps(id, on) {
  const st = opsState[id];
  const box = document.querySelector(`input[data-ops="${id}"]`);
  const status = document.getElementById("ops-status-" + id);
  if (on && !st.loaded && st.cfg.type === "raster") {
    map.addSource("ops-" + id, {
      type: "raster", tiles: [st.cfg.tiles], tileSize: 256,
      maxzoom: st.cfg.max_native_zoom || 12,
      attribution: st.cfg.attribution || "",
    });
    map.addLayer({
      id: "ops-fill-" + id, type: "raster", source: "ops-" + id,
      paint: { "raster-opacity": 0.7 },
    }, map.getLayer("clusters") ? "clusters" : undefined);
    st.loaded = true;
    if (status) status.textContent = "30 m tiles · 2020–2025";
  }
  if (on && !st.loaded && !st.loading) {
    st.loading = true;
    if (status) status.textContent = "loading…";
    try {
      const r = await fetch("../" + st.cfg.snapshot_file.replace(/\\/g, "/"));
      if (!r.ok) throw new Error("HTTP " + r.status);
      const fc = await r.json();
      st.range = annotateYears(fc, st.cfg);
      map.addSource("ops-" + id, { type: "geojson", data: fc });
      const before = map.getLayer("clusters") ? "clusters" : undefined;
      map.addLayer({
        id: "ops-fill-" + id, type: "fill", source: "ops-" + id,
        paint: { "fill-color": opsFillColor, "fill-opacity": 0.3 },
      }, before);
      map.addLayer({
        id: "ops-line-" + id, type: "line", source: "ops-" + id,
        paint: { "line-color": OPS_LINE, "line-width": 0.8, "line-opacity": 0.7 },
      }, before);
      map.on("click", "ops-fill-" + id, e => opsPopup(st.cfg, e.features[0], e.lngLat));
      map.on("mouseenter", "ops-fill-" + id, () => (map.getCanvas().style.cursor = "pointer"));
      map.on("mouseleave", "ops-fill-" + id, () => (map.getCanvas().style.cursor = ""));
      st.loaded = true;
      if (status) status.textContent = fc.features.length.toLocaleString() + " units" +
        (st.range ? ` · ${st.range.min}–${st.range.max}` : "");
    } catch (e) {
      st.loading = false;
      if (box) box.checked = false;
      if (status) status.textContent = "load failed — is the server running? click to retry";
      return;
    }
    st.loading = false;
  }
  st.visible = on;
  if (st.loaded) {
    const vis = on ? "visible" : "none";
    map.setLayoutProperty("ops-fill-" + id, "visibility", vis);
    if (map.getLayer("ops-line-" + id)) map.setLayoutProperty("ops-line-" + id, "visibility", vis);
  }
}

/* Render dates readably in popups: epoch millis and ISO strings -> YYYY-MM-DD. */
function fmtVal(key, v) {
  const num = Number(v);
  if (Number.isFinite(num) && num > 1e11 && num < 1e13 && DATEISH_KEY.test(key)) {
    return new Date(num).toISOString().slice(0, 10);
  }
  if (typeof v === "string" && /^\d{4}-\d{2}-\d{2}T/.test(v)) return v.slice(0, 10);
  return String(v);
}

function opsPopup(cfg, f, lngLat) {
  const p = f.properties;
  const fields = (cfg.popup_fields && cfg.popup_fields.length ? cfg.popup_fields : Object.keys(p).slice(0, 6));
  const kv = fields
    .filter(k => p[k] !== null && p[k] !== undefined && p[k] !== "" && p[k] !== "Null")
    .map(k => `<b>${esc(k)}:</b> ${esc(fmtVal(k, p[k]))}`);
  if (p._year) kv.push(`<b>Year:</b> ${p._year}`);
  new maplibregl.Popup({ closeButton: false, maxWidth: "320px" })
    .setLngLat(lngLat)
    .setHTML(
      `<div class="pop-name">${esc(cfg.title)}</div>` +
      `<div class="pop-kv">${kv.join("<br>") || "(no attributes)"}</div>`
    )
    .addTo(map);
}

/* Build the static ops date legend. */
(function opsLegend() {
  const el = document.getElementById("ops-legend");
  if (!el) return;
  el.innerHTML = OPS_STEPS.map(s =>
    `<span class="leg"><span class="swatch poly" style="background:${s.color}"></span>${s.label}</span>`
  ).join("") + `<span class="leg"><span class="swatch poly" style="background:${OPS_NODATE}"></span>no date</span>` +
  `<span class="leg"><span class="swatch poly" style="background:#e34948"></span>satellite loss</span>`;
})();

/* ----------------------------------------------------------- analysis grid */

/* Sequential ramp (reference palette blue, light -> dark), one metric at a time. */
const GRID_RAMP = ["#cde2fb", "#9ec5f4", "#6da7ec", "#3987e5", "#256abf", "#184f95"];

const GRID_METRICS = {
  iy: {
    label: "Harvest intensity (satellite)", unit: "% of forest / yr",
    breaks: [0.25, 0.5, 1, 2, 3.5],
    value: ["get", "iy"], filter: ["==", ["typeof", ["get", "iy"]], "number"],
  },
  ds: {
    label: "Distance to sawlog mill", unit: "miles",
    breaks: [15, 30, 50, 75, 100],
    value: ["get", "ds"], filter: ["==", ["typeof", ["get", "ds"]], "number"],
  },
  dp: {
    label: "Distance to pulp/pellet mill", unit: "miles",
    breaks: [15, 30, 50, 75, 100],
    value: ["get", "dp"], filter: ["==", ["typeof", ["get", "dp"]], "number"],
  },
  act: {
    label: "Permitted + federal harvest", unit: "acres (recent filings)",
    breaks: [500, 2000, 5000, 10000, 20000],
    value: ["+", ["get", "pa"], ["get", "xa"]],
    filter: [">", ["+", ["get", "pa"], ["get", "xa"]], 0],
  },
};

let gridLoaded = false;
let gridMetric = "none";

function buildGridControls() {
  const box = document.getElementById("grid-toggles");
  if (!box) return;
  const opts = [["none", "None (hide)"]].concat(Object.entries(GRID_METRICS).map(([k, m]) => [k, m.label]));
  box.innerHTML = opts.map(([k, label]) =>
    `<label class="row"><input type="radio" name="gridmetric" value="${k}"${k === "none" ? " checked" : ""}>` +
    `<span>${label}</span></label>`
  ).join("") + `<span class="spin" id="grid-status"></span>`;
  for (const r of box.querySelectorAll("input")) {
    r.addEventListener("change", () => setGridMetric(r.value));
  }
}

async function setGridMetric(key) {
  gridMetric = key;
  const status = document.getElementById("grid-status");
  const legend = document.getElementById("grid-legend");
  if (key === "none") {
    if (map.getLayer("grid-fill")) map.setLayoutProperty("grid-fill", "visibility", "none");
    if (legend) legend.innerHTML = "";
    return;
  }
  if (!gridLoaded) {
    if (status) status.textContent = "loading grid…";
    try {
      const r = await fetch("../data/analysis/activity_grid.geojson");
      if (!r.ok) throw new Error("HTTP " + r.status);
      const fc = await r.json();
      map.addSource("grid", { type: "geojson", data: fc });
      const anchor = map.getStyle().layers.find(l => l.id.startsWith("ops-") || l.id === "clusters");
      map.addLayer({
        id: "grid-fill", type: "fill", source: "grid",
        paint: { "fill-opacity": 0.55, "fill-color": "#000000", "fill-outline-color": "rgba(0,0,0,0)" },
      }, anchor ? anchor.id : undefined);
      map.on("click", "grid-fill", e => {
        // let mills/ops popups win when stacked
        const above = map.queryRenderedFeatures(e.point).filter(f =>
          f.layer.id === "mill-points" || f.layer.id.startsWith("ops-fill-"));
        if (!above.length) gridPopup(e.features[0], e.lngLat);
      });
      gridLoaded = true;
      if (status) status.textContent = fc.features.length.toLocaleString() + " cells";
    } catch (e) {
      if (status) status.textContent = "grid not built yet — run pipeline/build_grid.py";
      const noneRadio = document.querySelector('input[name="gridmetric"][value="none"]');
      if (noneRadio) noneRadio.checked = true;
      gridMetric = "none";
      return;
    }
  }
  const m = GRID_METRICS[key];
  const step = ["step", m.value, GRID_RAMP[0]];
  m.breaks.forEach((b, i) => step.push(b, GRID_RAMP[i + 1]));
  map.setPaintProperty("grid-fill", "fill-color", step);
  map.setFilter("grid-fill", m.filter);
  map.setLayoutProperty("grid-fill", "visibility", "visible");
  const labels = ["< " + m.breaks[0]]
    .concat(m.breaks.slice(0, -1).map((b, i) => b + "–" + m.breaks[i + 1]))
    .concat(["≥ " + m.breaks[m.breaks.length - 1]]);
  if (legend) legend.innerHTML = labels.map((l, i) =>
    `<span class="leg"><span class="swatch poly" style="background:${GRID_RAMP[i]}"></span>${l}</span>`
  ).join("") + `<span class="leg" style="color:var(--muted)">${m.unit}</span>`;
}

function gridPopup(f, lngLat) {
  const p = f.properties;
  const rows = [
    ["Forest (c. 2020)", p.fa ? p.fa.toLocaleString() + " ac" : "—"],
    ["Satellite loss 2020+", p.la ? p.la.toLocaleString() + " ac" : "—"],
    ["Harvest intensity", p.iy !== null && p.iy !== undefined ? p.iy + " %/yr" : "—"],
    ["Permitted harvest", p.pa ? p.pa.toLocaleString() + " ac" : "—"],
    ["Federal (FACTS)", p.xa ? p.xa.toLocaleString() + " ac" : "—"],
    ["Nearest sawlog mill", p.ds + " mi"],
    ["Nearest pulp/pellet mill", p.dp + " mi"],
  ];
  new maplibregl.Popup({ closeButton: false, maxWidth: "300px" })
    .setLngLat(lngLat)
    .setHTML(
      `<div class="pop-name">Grid cell (~150 sq mi)</div>` +
      `<div class="pop-kv">${rows.map(([k, v]) => `<b>${k}:</b> ${v}`).join("<br>")}</div>`
    )
    .addTo(map);
}

buildGridControls();

/* ------------------------------------------------------------------ utils */

function esc(s) {
  return s.replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
}

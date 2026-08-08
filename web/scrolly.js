/* Scrollytelling driver for story.html: sections scroll past a pinned map;
 * entering a section applies its named map state. Uses app.js globals.
 */
"use strict";

const STATES = {
  goal: { basemap: "streets", mills: "all", ops: [], grid: "none", cam: { c: [-95.5, 38.5], z: 3.8 } },
  "permits-net": { basemap: "streets", mills: ["pulp_paper"], ops: [], grid: "none", cam: { c: [-84.0, 32.0], z: 5.6 } },
  directories: { basemap: "streets", mills: "all", ops: [], grid: "none", cam: { c: [-83.4, 32.7], z: 6.2 } },
  coverage: { basemap: "streets", mills: ["sawmill"], ops: [], grid: "none", cam: { c: [-77.7, 41.0], z: 6.2 } },
  west: { basemap: "streets", mills: "all", ops: ["or_ferns", "wa_fpa_active", "ca_thp"], grid: "none", cam: { c: [-123.4, 44.5], z: 8.2 } },
  federal: { basemap: "streets", mills: "all", ops: ["usfs_facts"], grid: "none", cam: { c: [-122.2, 43.7], z: 8.2 } },
  south: { basemap: "satellite", mills: "all", ops: ["gfw_loss"], grid: "none", cam: { c: [-82.9, 31.7], z: 9.2 } },
  intensity: { basemap: "streets", mills: "all", ops: [], grid: "iy", cam: { c: [-86.5, 32.8], z: 5.4 } },
  distance: { basemap: "streets", mills: "all", ops: [], grid: "dp", cam: { c: [-95.5, 38.0], z: 4.2 } },
};

/* The story page is a guided read: lock direct map interaction so scrolling
 * always scrolls the article. */
for (const h of ["scrollZoom", "dragPan", "dragRotate", "doubleClickZoom", "touchZoomRotate", "keyboard", "boxZoom"]) {
  map[h].disable();
}

let currentState = null;
let applying = false;
let pendingState = null;

async function applyState(name) {
  const s = STATES[name];
  if (!s) return;
  if (applying) { pendingState = name; return; }
  applying = true;
  currentState = name;
  try {
    setBasemap(s.basemap);
    if (allMills) {
      const want = s.mills === "all" ? Object.keys(SERIES) : s.mills;
      enabledTypes.clear();
      want.forEach(k => enabledTypes.add(k));
      applyMillFilter();
    }
    for (const id of Object.keys(opsState)) {
      await toggleOps(id, s.ops.includes(id));
    }
    await setGridMetric(s.grid);
    map.flyTo({ center: s.cam.c, zoom: s.cam.z, duration: 1800, essential: true });
  } catch (e) { /* keep scrolling even if a layer fails */ }
  applying = false;
  if (pendingState && pendingState !== name) {
    const next = pendingState;
    pendingState = null;
    applyState(next);
  } else {
    pendingState = null;
  }
}

const steps = [...document.querySelectorAll(".step")];
const io = new IntersectionObserver(entries => {
  for (const en of entries) {
    if (!en.isIntersecting) continue;
    steps.forEach(s => s.classList.toggle("active", s === en.target));
    const state = en.target.dataset.state;
    if (state && state !== currentState) applyState(state);
  }
}, { rootMargin: "-42% 0px -42% 0px" });
steps.forEach(s => io.observe(s));

/* Ops configs load asynchronously after map 'load'; if the reader has already
 * scrolled to a section by then, re-apply it once configs exist. */
map.on("load", () => {
  setTimeout(() => { if (currentState) { const c = currentState; currentState = null; applyState(c); } }, 800);
});

# US Lumber Mill Map — Data Landscape Dossier

Compiled 2026-08-07 from a multi-agent web research sweep (6 research domains + completeness gap-check + fact-check of load-bearing claims against primary sources). Each source lists what it contains, resolution, freshness, access, and hard limitations.

# DOMAIN: fia
## FIA DataMart 2.0 (FIADB downloads)
URL: https://apps.fs.usda.gov/fia/datamart/datamart.html
WHAT: Full public FIA database (FIADB): per-state and entire-CONUS CSV zip archives and SQLite databases, standard tables, FVS input files, desktop EVALIDator, FIADB load history and user guides. Contains plot/tree-level records (with fuzzed/swapped coordinates) plus population-estimation tables.
RESOLUTION: Plot-level records (~1 plot per 6,000 forested acres); estimates computable to county level. Temporal: rolling annual panels, plots remeasured every 5-10 yr.
FRESHNESS: States reloaded on a rolling ~annual basis as new panels are processed; per-state load history published on the site
ACCESS: free download | COST: free
LIMITS: Sample-based - small-area (county) estimates have large sampling errors, worst for growth/removals; coordinates fuzzed up to 1 mile and up to 20-25% of private plots swapped within county; entire-US downloads are multi-GB

## EVALIDator + FIADB-API
URL: https://apps.fs.usda.gov/fiadb-api/evalidator (docs: https://apps.fs.usda.gov/fiadb-api/)
WHAT: Population estimates with sampling errors from FIADB: timberland area, growing-stock volume, net annual growth, annual removals (incl. harvest removals), mortality, biomass/carbon; cross-tabulated by county, ownership, species, stand class. REST 'fullreport' endpoint mirrors the web tool; supports circle retrievals around a lat/lon (radius 10-5,000 mi).
RESOLUTION: State, county, or arbitrary circle around a point; each estimate tied to a state inventory evaluation (EVALID = FIPS+year)
FRESHNESS: Tracks latest loaded state evaluations; varies by state
ACCESS: free web tool + free keyless REST API (JSON/XML/HTML/flat) | COST: free
LIMITS: API documentation self-described as under construction; no published rate limits or SLA; no polygon retrievals (circles only); county-level sampling errors can be very large, especially for removals

## FIA Spatial Data Services (plot coordinate policy)
URL: https://research.fs.usda.gov/programs/fia/sds
WHAT: Policy page for plot-location confidentiality (fuzzing/swapping details) and services: in-house spatial overlays and summaries against customer polygons, and the Material Transfer Agreement route to true coordinates.
RESOLUTION: Public coordinates accurate to ~0.5-1 mile; swapped plots accurate only to county
FRESHNESS: Standing policy under Food Security Act of 1985 Sec. 1770 (7 U.S.C. 2276)
ACCESS: policy page free; in-house overlays by request; true coordinates via MTA only | COST: free (staff-time queue for overlay requests)
LIMITS: MTA process takes several months with no guarantee of approval; fines up to $10,000 for coordinate disclosure; overlays done in-house so no raw true-location data ever leaves FIA

## TreeMap (2016 / 2020 / 2022 CONUS)
URL: https://research.fs.usda.gov/firelab/products/dataandtools/treemap-tree-level-model-united-states-forests (data: USFS Research Data Archive RDS-2021-0074, RDS-2025-0031, RDS-2025-0032; viewer: https://apps.fs.usda.gov/lcms-viewer/treemap.html; GEE: USFS/GTAC/TreeMap/v2022)
WHAT: Wall-to-wall 30 m raster of CONUS where each forested pixel is assigned the most-similar FIA plot ID (random-forest imputation on LANDFIRE + Daymet targets); per-pixel tree lists, volume, biomass, TPA, basal area, forest type derivable by joining to FIADB.
RESOLUTION: 30 m spatial; vintages circa 2016, 2020, 2022
FRESHNESS: Latest vintage circa 2022 (released 2025); episodic updates, no fixed cadence
ACCESS: free download (Research Data Archive) + Google Earth Engine + web viewer | COST: free
LIMITS: Model-imputed - pixel-level accuracy limited, intended for mid-scale analysis; ~4 GB dataset; imputation can misplace species/volume locally, so basket totals should be cross-checked against plot-based estimates

## BIGMAP (species aboveground biomass rasters)
URL: https://data.fs.usda.gov/geodata/rastergateway/bigmap/index.php
WHAT: 30 m CONUS rasters of aboveground live tree biomass in tons/acre: one total layer plus 327 individual species layers, produced by k-NN/ordination imputation of 212,978 FIA plots onto 2014-2018 Landsat 8 harmonic time series, modeled per 36 ecological provinces.
RESOLUTION: 30 m spatial; single vintage representing 2014-2018 conditions
FRESHNESS: One-off circa 2014-2018 product; no announced refresh
ACCESS: free download (zip per species) + ArcGIS image services | COST: free
LIMITS: Vintage now ~8-12 years old; biomass only (no merchantable-volume or growth/removals layers); modeled surface, not suitable as sole basis for defensible local volume totals

## National Resource Use Monitoring / TPO data downloads and interactive tool (drain-side complement)
URL: https://research.fs.usda.gov/products/dataandtools/national-resource-use-monitoring-data-downloads (tool: https://research.fs.usda.gov/products/dataandtools/timber-products-output-tpo-interactive-reporting-tool)
WHAT: County-level estimates of roundwood products harvested, logging residue, mill residue, residential fuelwood, and other removals, from annual surveys of primary wood-processing mills combined with FIA inventory; described by USFS as the most disaggregated publicly available state/county data.
RESOLUTION: State and county of harvest, by species group and product; annual survey basis
FRESHNESS: Annual TPO surveys; published estimates lag survey year
ACCESS: free download (xlsx) + interactive map/reporting tool | COST: free
LIMITS: Individual mill responses are confidential - only aggregated county/state estimates are published; survey nonresponse imputed; county-of-harvest attribution is survey-derived, not tracked shipments

## Nationwide Forest Inventory program page (sample design and cadence)
URL: https://research.fs.usda.gov/programs/nfi (program hub: https://research.fs.usda.gov/programs/fia)
WHAT: Design documentation: national grid of permanent plots at ~1 plot per 6,000 acres, 4-subplot cluster design, annualized panels, remeasurement every 5-10 years by region; hub links to all data/tool products.
RESOLUTION: Design-level reference (plot density and remeasurement cycle)
FRESHNESS: Current program description as of Aug 2026
ACCESS: free web pages | COST: free
LIMITS: Descriptive only; actual per-state currency must be checked in FIADB load history

## KEY FACTS (fia)
- FIA is a plot-based sample, not a census: roughly one permanent field plot per 6,000 acres of forest, with plots remeasured every 5-10 years under a rolling annual-panel design (source: https://research.fs.usda.gov/programs/nfi and /programs/fia). All estimates carry sampling errors that grow as the geographic area shrinks, so county-level growth/removals estimates can have very large sampling errors.
- EVALIDator (web) and the FIADB-API (REST) produce exactly the supply-side numbers needed per wood basket: area of timberland, net volume of growing stock, annual net growth, annual removals including harvest removals, and mortality, cross-tabulated by county, ownership, species group, stand size, etc. County-level grouping is explicitly supported (verified at https://apps.fs.usda.gov/fiadb-api/ and https://apps.fs.usda.gov/fiadb-api/evalidator).
- EVALIDator supports 'circle retrievals': estimates computed for a circle defined by latitude, longitude, and radius (form allows 10-5,000 miles), and the FIADB-API fullreport endpoint accepts the same lat/lon/radius parameters. This means timber supply (area, volume, growth, removals) can be computed programmatically around each mill's coordinates without any GIS work - this is the single most feasibility-relevant capability found.
- The FIADB-API is free, keyless, and returns JSON/XML/HTML plus flat variants (NJSON etc.). The primary endpoint is 'fullreport'; evaluations are addressed by EVALID-style codes (state FIPS + year, e.g. 102020 = Delaware 2020). The docs page (https://apps.fs.usda.gov/fiadb-api/) says documentation is 'under construction' and states no rate limits - bulk throughput for thousands of mill-centric queries is untested.
- The entire FIA database (FIADB) is freely downloadable from FIA DataMart 2.0 (https://apps.fs.usda.gov/fia/datamart/datamart.html): per-state or entire-CONUS CSV zip archives (apps.fs.usda.gov/fia/datamart/CSV/CSV_FIADB_ENTIRE.zip) and SQLite databases (apps.fs.usda.gov/fia/datamart/Databases/SQLite_FIADB_ENTIRE.zip), plus standard tables and FVS input files. This enables fully offline custom-area estimation (e.g., with the rFIA or FIESTA R packages).
- Public plot coordinates in FIADB are deliberately degraded ('fuzzed and swapped') under the Food Security Act of 1985 Section 1770 (7 U.S.C. 2276): most plot coordinates are randomly relocated within 0.5 mile of truth (remainder up to 1 mile, ~500-acre uncertainty area), and up to 20-25% of private forested plot coordinates are swapped with a similar plot within the same county (source: https://research.fs.usda.gov/programs/fia/sds). Because swapping stays within-county, county-level estimates are unaffected; sub-county/sub-basket spatial precision is limited but negligible at typical 50-100 mile procurement radii.
- True plot coordinates are essentially unavailable: access requires a Material Transfer Agreement through FIA Spatial Data Services, legal review takes 'several months' with no guarantee of approval; SDS instead offers to run spatial overlays/summaries in-house against customer-supplied polygons (https://research.fs.usda.gov/programs/fia/sds).
- TreeMap provides wall-to-wall 30 m rasters of CONUS where every forested pixel carries an imputed FIA plot ID, from which per-pixel tree lists, growing-stock volume, biomass, trees per acre, basal area, and forest type can be derived. Three vintages exist: circa 2016 (RDS-2021-0074), circa 2020 (RDS-2025-0031), and circa 2022 (RDS-2025-0032); free downloads from the USFS Research Data Archive, a web viewer (https://apps.fs.usda.gov/lcms-viewer/treemap.html), and it is in the Google Earth Engine catalog (USFS/GTAC/TreeMap/v2022).
- BIGMAP provides 30 m aboveground live tree biomass rasters for CONUS (total plus 327 individual species layers, tons/acre), built from 2014-2018 Landsat 8 time series imputed with 212,978 FIA plots; free zip downloads and image services at https://data.fs.usda.gov/geodata/rastergateway/bigmap/. Its vintage (2014-2018) is now old relative to TreeMap 2022.
- TreeMap/BIGMAP are model-imputed products: excellent for mapping the spatial distribution of supply within a wood basket and for pixel-level screening, but pixel-scale accuracy is limited and USFS positions them for mid-scale analysis - defensible wood-basket volume totals should come from the plot-based EVALIDator/FIADB-API estimates, with rasters used for spatial allocation.
- FIA-plot-based 'removals' are not the same as harvest flow data: the drain side is better measured by the companion Timber Products Output (TPO) mill surveys under National Resource Use Monitoring, which publish county-level roundwood harvest by product and species ('the most disaggregated state and county level data publicly available', xlsx downloads at https://research.fs.usda.gov/products/dataandtools/national-resource-use-monitoring-data-downloads). Comparing FIA growth vs. TPO/EVALIDator removals per basket is exactly the oversubscription test the project wants.
- Data currency varies by state: states load new inventory panels on a rolling (roughly annual) basis and DataMart publishes a FIADB load history; the most recent EVALID differs by state, and Western states with 10-year remeasurement cycles are less current than Eastern states.
## OPEN QUESTIONS (fia)
- FIADB-API rate limits and bulk-use policy are unpublished (docs 'under construction') - need an empirical throughput test before scripting thousands of mill-centric circle retrievals; fallback is offline computation from the downloaded SQLite FIADB.
- Is the 10-mile minimum radius on EVALIDator circle retrievals a hard API floor? Irrelevant for typical 50-100 mile wood baskets but worth confirming for dense mill clusters where overlapping circles double-count supply.
- How closely do TreeMap/BIGMAP raster volume sums match plot-based EVALIDator estimates at wood-basket scale (50-100 mile radii)? A validation pass against state/county totals is needed before using rasters for supply allocation.
- Per-state data currency: which states' latest EVALIDs are pre-2020? Pull the FIADB load history / POP_EVAL tables to build a currency map before promising a uniform national vintage.
- How to reconcile FIA plot-based removals with TPO mill-survey harvest volumes where they disagree (different methods, different reference years) - which becomes the canonical 'drain' number per basket?
- Is a successor to BIGMAP (post-2018 vintage) planned, or is TreeMap 2022 the freshest wall-to-wall FIA-based raster?
- Circle retrievals are straight-line radius only - no polygon retrieval in EVALIDator. Custom procurement-zone polygons (e.g., drive-time based) require either offline plot-level computation with fuzzed coordinates or an SDS in-house overlay request (months).

# DOMAIN: tpo
## TPO Interactive Reporting Tool (USFS FIA/NRUM)
URL: https://research.fs.usda.gov/products/dataandtools/timber-products-output-tpo-interactive-reporting-tool (viz: https://public.tableau.com/views/TPOREPORTINGTOOL/MakeSelection)
WHAT: Interactive Tableau dashboard of TPO estimates: timber products (roundwood production by product type and species), logging residue, mill residue, residential fuelwood, and other removals, selectable by state(s) or counties and year. This is the primary public interface to the modern national TPO database.
RESOLUTION: County and state. Temporal: survey-year estimates; for southern states the time series runs 1997, 1999, 2001... (periodic) then annual from ~2018 through 2024.
FRESHNESS: Actively maintained: viz first published Aug 26, 2020, last republished Jul 16, 2026 (observed on the Tableau page). Southern states current through survey year 2024; coverage limited to 'states processed utilizing the newest methodology,' with more states added as resources permit.
ACCESS: Free interactive tool (Tableau Public); no API. Tableau's built-in Download button allows crosstab/summary-data export but there is no documented bulk endpoint from the viz itself (bulk data is via the NRUM Box download). | COST: free
LIMITS: No mill-level data — county/state aggregates only. Only covers states processed through the new national database (South is current; North largely stops at 2018-2021 vintages; West on a different track). Mill-type breakdowns suppressed unless >=3 facilities of that type in the state. Estimates may be revised after publication.

## NRUM Data Downloads (bulk TPO+HU county files)
URL: https://research.fs.usda.gov/products/dataandtools/national-resource-use-monitoring-data-downloads (Box folder: https://usfs-public.app.box.com/s/y4ziirdb9v7zardus0cuajh7ziy9b2id)
WHAT: Downloadable xlsx files combining TPO mill-survey data, Harvest Utilization study data, FIA inventory data, and DOE residential fuelwood estimates. FS describes these as 'the most disaggregated state and county level data publicly available' for roundwood products, logging residue, mill residue, residential fuelwood, and other removals. Folder includes a data dictionary and a reference spreadsheet listing exactly which states/years are included.
RESOLUTION: County (and state); annual survey years for states in the national database, plus historical years.
FRESHNESS: Updated as states are processed; 'data for more states and years will be added as they become available.' Page last updated Jan 2026 era; southern 2024 data flowing through in 2026.
ACCESS: Free download (public Box folder), xlsx format only | COST: free
LIMITS: xlsx only (no API, no GIS layer); state coverage uneven — must check the reference spreadsheet (Box file id 944786629777) for the authoritative state/year list; county aggregates only, no mill identities or mill-level volumes.

## TPO One-Click Factsheets
URL: https://research.fs.usda.gov/products/dataandtools/timber-products-output-tpo-one-click-factsheets (viz: https://publicdashboards.dl.usda.gov/t/NRE_PUB/views/Timber_Products_Output_Factsheet/StateSelection)
WHAT: Click a state, get a real-time factsheet: statewide production by product/species, number and types of primary mills, a MAP of mill points classified by mill type (sawmill, pulp/paper, composite panel, biomass/energy) and species processed, roundwood exports/imports/retained, production by ownership class, mill residue volumes and uses. The static per-state PDF equivalents are published on Treesearch as annual Resource Updates (e.g., 'Timber Product Output and Use for Tennessee, 2024', RU FS-797, Feb 2026).
RESOLUTION: State-level factsheet built on county-level data; mill map shows individual mill points by type (no volumes attached).
FRESHNESS: 2024-survey-year factsheets published Feb-May 2026 for southern states (AR, MS, NC, OK, SC, TN, TX confirmed); i.e., roughly a 14-24 month lag. Northern states much staler (e.g., Michigan's latest state RU is survey year 2018).
ACCESS: Free interactive tool (USDA Tableau server) + free PDF Resource Updates via Treesearch (e.g., https://research.fs.usda.gov/download/treesearch/80083.pdf) | COST: free
LIMITS: Mill points on the map carry type/species only, never production or capacity; states not yet in the national database have no factsheet; 'factsheet estimates may not match table estimates due to data refinements.'

## NRUM Wood Movements Factsheets (the flow product)
URL: https://research.fs.usda.gov/products/dataandtools/nrum-wood-movements-factsheets (viz: https://publicdashboards.dl.usda.gov/t/NRE_PUB/views/Wood_Flow_Factsheet/StateSelection)
WHAT: Domestic and international roundwood flow: per state, retained vs exported vs imported volumes by product (pulpwood, saw logs, veneer, composite panel, poles/posts/pilings, bioenergy/fuelwood, misc.) and by partner state, with multi-year trend (2019-2024 observed). Static PDF versions published as state Wood Flow Analyses (e.g., '2024 Florida Wood Flow Analysis', RU FS-838, May 2026: FL exported 84,690 MCF, imported 116,596 MCF, retained 280,127 MCF, with source/destination state shares by product).
RESOLUTION: State-to-state flow matrix by product and species group; annual, 2019+ for covered states. NO county-to-county or mill-level flows.
FRESHNESS: Page updated Jan 28, 2026; 2024-survey-year flow analyses published spring 2026 for southern states.
ACCESS: Free interactive tool + free PDFs via Treesearch (e.g., https://research.fs.usda.gov/download/treesearch/80576.pdf) | COST: free
LIMITS: Flows are interstate only — the county-of-origin detail mills report is published only as county harvest totals, not as origin-destination pairs; coverage restricted to newest-methodology states.

## National TPO 'Roundwood Received for Processing' questionnaire (OMB 0596-0010)
URL: https://www.reginfo.gov/public/do/DownloadDocument?objectID=68145100
WHAT: The actual mill survey form. Each mill reports: company name/address, actual mill location county and lat/lon (decimal degrees), contact, mill status (new/active/idle/closed/dismantled), employees, year established, annual capacity + unit, mill type (band/circular/chip-n-saw/gang/scragg/portable sawmill, pulp, cooperage, post-pole-piling, cabin log, shingle, export, etc.), primary product mix (%), total roundwood receipts + unit, % urban wood, % salvage, sourcing (% from mill's own county / rest of state / each other state, plus a check-the-counties map of source counties), normal one-way procurement radius in miles, species mix (%), and disposition of bark/coarse/fine residues across 12 use categories. Estimated burden 30 min/response.
RESOLUTION: Mill-level collection (exact coordinates and county-level sourcing) — but published only as county/state aggregates.
FRESHNESS: Survey conducted annually nationwide since 2019 (South/North except Maine; West from ~2020), previously a periodic census at varying regional frequencies.
ACCESS: Form PDF free on reginfo.gov (OMB inventory); the microdata itself is NOT accessible to the public. | COST: free (form only)
LIMITS: Survey is VOLUNTARY ('This survey is voluntary. While you are not required to respond...'), so nonresponse imputation affects estimates (see USFS TPO item-nonresponse research, https://research.fs.usda.gov/treesearch/66110). Confidentiality promise on the form: 'All information is held in confidentiality and used only for statistical reports. NO individual mill production data will be released.'

## Confidentiality statute: Food Security Act of 1985 sec. 1770 (7 U.S.C. 2276)
URL: https://www.federalregister.gov/documents/2005/03/09/05-4533/forest-inventory-and-analysis-data-management
WHAT: Legal basis for FIA/TPO respondent confidentiality: USDA must keep non-aggregated, individually identifiable survey data strictly confidential; disclosure of respondent identity or unaggregated data is prohibited (FOIA exemption statute, 7 U.S.C. 2276). NRUM program page states: 'Individual mill information is strictly confidential. By law, we do not release mill-identifying information to anyone, be they another government agency or a private citizen.'
RESOLUTION: n/a (policy)
FRESHNESS: 
ACCESS: Public record | COST: free
LIMITS: Means mill-level TPO production/receipts microdata can never be FOIA'd or licensed — county aggregates, the >=3-mills-per-type rule, and county combining (old retrieval system flagged combined counties with asterisks 'due to data sensitivity') are hard floors on granularity. Exception: mill NAME/ADDRESS/type can appear in public 'Regional/Statewide Industry' directories and maps unless the mill checks the opt-out box on the survey form.

## NRUM program page (survey design + reporting rules)
URL: https://research.fs.usda.gov/programs/nrum
WHAT: Program of record for TPO + Harvest Utilization. Documents: annual 'modified stratified random sample of active primary wood processing facilities' (since 2019; formerly periodic census), variables collected (mill location, volume received by roundwood product, species, geographic origin, residue generation/use), aggregation to county/state, and the suppression rule (mill-type detail reported only when >=3 facilities of that type in the state). Sample design formally documented in Westfall et al. 2022, GTR NRS-207.
RESOLUTION: County/state publication; annual cadence
FRESHNESS: 
ACCESS: Free; contact SM.FS.RSP@usda.gov | COST: free
LIMITS: The shift from census to stratified sample (2019+) means small-mill county estimates carry sampling + imputation error that is not always published alongside the point estimates.

## Primary Forest Products Locator / Mill Map (SGSF + USFS + Southern Regional Extension Forestry)
URL: https://primary.forestproductslocator.org/mill-map
WHAT: Public interactive directory and map of primary wood-product mills (the 'directories and/or maps' the TPO form's opt-out refers to): mill name, location, wood type and mill type filters, state/county filters, mill list view, and an export option. Companion secondary-products directory exists for six southern states.
RESOLUTION: Individual mill points (name/address/type) — no production volumes.
FRESHNESS: Maintained by SREF; fed by state forestry agency directories tied to the TPO survey cycle.
ACCESS: Free interactive tool with list/export | COST: free
LIMITS: Southern-centric (Southern Group of State Foresters partnership); mills that opted out of directory listing are absent; no capacity/production data; completeness varies by state agency diligence.

## KEY FACTS (tpo)
- TPO publishes at COUNTY and STATE level only. Mill-level production, receipts, and capacity are collected but never released: the survey form promises 'NO individual mill production data will be released,' and the NRUM page states mill-identifying information is not released to anyone by law. Legal basis is Food Security Act of 1985 sec. 1770 (7 U.S.C. 2276), the same statute protecting FIA plot data; it is a FOIA exemption, so this is a permanent floor, not a policy choice.
- Crucial nuance for a mill map: mill NAME, ADDRESS, and TYPE are semi-public. The TPO questionnaire includes an opt-out checkbox to withhold name/address from 'Regional/Statewide Industry' directories and/or maps — meaning non-opted-out mills DO appear in public directories (e.g., primary.forestproductslocator.org mill map) and as typed points on the TPO One-Click Factsheet maps. So mill locations/types are buildable from public sources; mill-level VOLUMES are not.
- Suppression rules on the public aggregates: roundwood volumes are reported by mill type only when >=3 facilities of that type exist in the state, and the legacy county retrieval system combined counties 'due to data sensitivity' (asterisked in output).
- The survey (OMB 0596-0010, ~30 min burden, VOLUNTARY) collects exactly the supply-shed variables the project needs — per-mill receipts, % of wood from own county / rest of state / each other state, a county-checkbox sourcing map, one-way procurement radius (miles), species mix, capacity, employment, mill status — but all of it surfaces publicly only as county harvest estimates and state-level flow totals.
- Public FLOW data exists but only state-to-state: the NRUM Wood Movements Factsheets (publicdashboards.dl.usda.gov, NRE_PUB/Wood_Flow_Factsheet) and annual state Wood Flow Analysis PDFs give retained/imported/exported roundwood by product and partner state, annually 2019-2024 (e.g., FL 2024: exported 84,690 MCF, imported 116,596 MCF, retained 280,127 MCF; imports 57% from GA, 37% AL, 6% MS). County-to-county or mill-shed flows are not published.
- Survey mechanics: periodic regional census historically (southern time series 1997, 1999, 2001, ... visible in the tool); since 2019 an ANNUAL modified stratified random sample nationwide (North+South except Maine in 2019, West from ~2020). Design documented in Westfall et al. 2022, GTR NRS-207.
- Currency is uneven by region: southern states are current through survey year 2024 (Resource Updates FS-79x/FS-838 published Feb-May 2026 — a 14-24 month lag); Michigan's latest state TPO update is survey year 2018; the interactive tool only contains 'states processed utilizing the newest methodology.' The authoritative state/year coverage list is the reference spreadsheet in the NRUM Box folder (file 944786629777).
- Bulk download path: NRUM Data Downloads public Box folder (usfs-public.app.box.com/s/y4ziirdb9v7zardus0cuajh7ziy9b2id), xlsx only, described by FS as the most disaggregated public state/county data (roundwood products, logging residue, mill residue, residential fuelwood, other removals); includes a data dictionary. No API, no GIS service.
- The TPO Interactive Reporting Tool is a Tableau Public viz (public.tableau.com/views/TPOREPORTINGTOOL/MakeSelection), first published Aug 2020, last republished Jul 16, 2026, ~149k views — actively maintained; county/state estimates by year; the old SRS TPO retrieval system URLs now 301-redirect and are dead.
- For the supply-demand ('wood basket') goal: TPO gives the demand-side denominator (county-level roundwood receipts/production, mill counts by type, state flow adjustments) and FIA gives supply (growth/removals), but the mill-level demand attribution will have to be modeled (e.g., allocate county receipts to directory-derived mill points by type/capacity) because the linking microdata is statutorily confidential.
## OPEN QUESTIONS (tpo)
- Exact current state/year coverage of the national TPO database: the reference spreadsheet at https://usfs-public.app.box.com/s/y4ziirdb9v7zardus0cuajh7ziy9b2id/file/944786629777 is the authority — the Box folder needs a browser/manual download to enumerate (Box shared links don't render for automated fetch; the Tableau viz itself sits behind a Salesforce bot-check).
- Whether Western states (OR, WA, ID, MT, CA) appear in the TPO interactive tool yet, or whether the PNW-RB mill survey series (University of Montana BBER cooperative) remains the current western source — the West joined the annual design ~2020 but no recent western state Resource Updates surfaced.
- How Maine is handled (explicitly excluded from the 2019 methodology adoption).
- Whether the Tableau Download button on TPOREPORTINGTOOL exposes full county-by-year crosstabs or only the on-screen summary (determines if scraping the viz adds anything over the Box xlsx files).
- Published error/uncertainty: whether sampling errors or imputation flags accompany county estimates in the NRUM xlsx files (check the data dictionary) — matters when comparing small counties.
- What fraction of mills opt out of the public directories (affects completeness of any directory-derived mill layer), and how frequently the Forest Products Locator ingests updated state directory data.

# DOMAIN: mills-open
## USDA FS Southern Research Station 'U.S. Wood-using Mill Locations' (historical national dataset)
URL: https://www.frames.gov/catalog/7731
WHAT: Point locations of all primary wood processors (sawmills, pulp, veneer/plywood, post/pole, chip, composite panel) in the continental US, compiled from FIA units, Texas Forest Service, Forest Products Laboratory, and PNW Research Station; excludes secondary processors. Original home was srs.fs.usda.gov/econ/data/mills/ with per-state spreadsheets and GIS coverages.
RESOLUTION: Facility points (geocoded); vintage frozen ~1999-2010 depending on region; never updated since
FRESHNESS: Last real data vintage ~2005-2010; FRAMES record touched Mar 2024 but points to a dead link
ACCESS: Effectively dead — original USFS URL 302-redirects to a generic FIA tools page; FRAMES record is metadata-only. Southern-states subset survives on Data Basin (free account, CC-BY 3.0): https://databasin.org/datasets/287d03a6c6ee495992ab6b1bba589ec0/ | COST: free
LIMITS: 15-25 years stale; capacity/status attributes thin; national file no longer hosted anywhere official; recovery requires archives or a records request

## USFS NRUM / Timber Products Output (TPO) data downloads and reporting tools
URL: https://research.fs.usda.gov/products/dataandtools/national-resource-use-monitoring-data-downloads
WHAT: County- and state-level estimates of roundwood product receipts, logging residue, mill residue, residential fuelwood, and other removals, built from the annual census of active primary mills plus FIA inventory. Companion interactive tool: https://research.fs.usda.gov/products/dataandtools/timber-products-output-tpo-interactive-reporting-tool ; one-click state factsheets include number and types of primary mills.
RESOLUTION: County (spatial); annual survey since 2019, earlier periodic; xlsx files via a public Box folder
FRESHNESS: Annual cadence since 2019; state coverage still being back-filled under the new methodology
ACCESS: free download (xlsx via Box) + interactive map tool; no API | COST: free
LIMITS: NO mill-level data: firm data confidential, published aggregated only, mill-type detail requires >=3 facilities per state; incomplete state coverage in the new national database so far

## EPA Facility Registry Service (FRS) geospatial downloads / ECHO
URL: https://www.epa.gov/frs/geospatial-data-download-service
WHAT: National registry of facilities of environmental interest with name, address, lat/lon, SIC/NAICS codes, and linked EPA program IDs; filter NAICS 321113 (sawmills) and 3211xx for primary wood processors. ECHO facility search (echo.epa.gov) offers the same universe with NAICS filtering and CSV export plus compliance data.
RESOLUTION: Facility points with lat/lon, national coverage
FRESHNESS: Current — CSV/KML vintage Aug 1 2026, geodatabase updated weekly
ACCESS: free download: national/state CSV, ESRI file geodatabase, KML, XML (e.g. https://ordsext.epa.gov/FLA/www3/national_frs.kmz); ECHO web search with CSV export | COST: free
LIMITS: Only facilities with environmental permits/reporting obligations — small sawmills without air/water permits are absent; NAICS frequently missing, stale, or non-primary; defunct facilities persist; no capacity data; heavy dedup/status cleaning needed

## Census County Business Patterns (CBP)
URL: https://www.census.gov/programs-surveys/cbp.html
WHAT: Annual establishment counts, employment, and payroll by county x 6-digit NAICS (321113 sawmills, 321212 veneer/plywood, etc.), by employment-size class — the benchmark for how many mills should exist in each county.
RESOLUTION: County x NAICS; annual
FRESHNESS: Latest vintage 2023 (released 2025); annual
ACCESS: free: CSV downloads (1986-present), data.census.gov tables, API (API now requires a free key — keyless requests rejected, verified 2026-08-07) | COST: free
LIMITS: Counts only — no names, addresses, or coordinates; noise infusion/suppression on payroll cells in thin counties; establishment != mill (headquarters vs plant edge cases)

## Primary Forest Products Network (SREF / Southern Group of State Foresters / USDA FS)
URL: https://primary.forestproductslocator.org/
WHAT: Directory + map of southern US primary forest products mills: sawmills, post/pole, veneer/plywood/panels, pulp/paper, mulch, shavings, firewood; per-mill company name, street address, coordinates, mill type, species (HW/SW). Mill list at /mill-list, map at /mill-map, with an export option.
RESOLUTION: Facility points, southern US states
FRESHNESS: Actively maintained ('Recent Updates: 100 mills') but no published cadence or dates
ACCESS: free web directory with export; no documented API | COST: free
LIMITS: Southern region only; no capacity figures; update discipline depends on state forestry agencies; exact state list not documented on site

## Georgia Forestry Commission — Primary Wood Using Industries (directory + live feature service)
URL: https://gatrees.org/forest-industry/wood-using-industries-directory/
WHAT: Statewide directory of wood-using industries (sawmill-softwood/hardwood, pulp, veneer, etc.) with map number, company, city/county, contact, species used; backed by a public ArcGIS feature service: https://services2.arcgis.com/iXA1dC6ldRMKRwra/arcgis/rest/services/Primary_Wood_Using_Industries_of_Georgia__Public_View/FeatureServer (193 features, verified by live REST count query).
RESOLUTION: Facility points, Georgia statewide
FRESHNESS: Feature service modified Jan 2025; PDF directory editions 2011/2019/2021
ACCESS: free: PDF directory (2021 edition) + queryable/downloadable ArcGIS REST feature service | COST: free
LIMITS: No capacity volumes; single state; maintained by GFC Forest Utilization staff on their own cycle

## Alabama Forestry Commission — Forest Industry Directory
URL: https://www.forestry.alabama.gov/Pages/Management/ForestIndustryDirectory.aspx
WHAT: Interactive GIS map app (gis.forestry.alabama.gov) of primary and secondary wood-using industries plus a PDF 'Primary Forest Industry Listing by County and Company' (forestry.alabama.gov/Pages/Informational/Images/Forestry_Primary_Industries.pdf); database refreshed via a 2019 survey with FIA/GIS/econ-dev staff.
RESOLUTION: Facility points (web map) / county listing (PDF), Alabama statewide
FRESHNESS: 2019 survey baseline; ongoing edits unclear
ACCESS: free interactive map + free PDF; underlying feature service potentially scrapeable via ArcGIS REST | COST: free
LIMITS: No published capacity; vintage anchored to 2019; bulk download not offered explicitly

## Oregon Forest Industry Directory (OSU Oregon Wood Innovation Center)
URL: https://www.orforestdirectory.com/
WHAT: Searchable directory of Oregon forest sector companies including primary mills (sawmills, plywood, chippers) with company pages, locations, products; run by Oregon State University's Oregon Wood Innovation Center.
RESOLUTION: Company/facility listings with location, Oregon statewide
FRESHNESS: Continuously maintained by OSU OWIC; no published cadence
ACCESS: free searchable website; no bulk download advertised | COST: free
LIMITS: No capacity data, no bulk export, mixes primary mills with secondary/value-added firms and equipment vendors (e.g. portable sawmill dealers) — requires category filtering

## Washington DNR — Washington State Mill Surveys
URL: https://dnr.wa.gov/data-dashboards-business-and-reports/washington-state-mill-surveys
WHAT: Biennial survey reports of WA wood processing: log sources by region/ownership, products (lumber, veneer/plywood, pulp, shakes, posts/poles), log exports; aggregate statistics, PDFs back to 2000s.
RESOLUTION: Aggregate state/region tables in PDF reports
FRESHNESS: STALE — last survey year 2016; program 'on indefinite hold' since COVID due to funding
ACCESS: free PDF downloads | COST: free
LIMITS: No current data; no public mill-level directory; Washington is the biggest coverage hole among major timber states

## Maine Forest Service — Wood Processor Reports + sawmill directory
URL: https://www.maine.gov/dacf/mfs/publications/general_publications.html
WHAT: Statutory (12 M.R.S. § 8884) annual Wood Processor Reports with wood volumes received by processors summarized by county, product, species (2023 report published June 2025, e.g. digitalmaine.com/for_docs/); plus a 2017 Directory of Maine's Stationary and Portable Sawmills and a 2010 Directory of Primary Wood Processors.
RESOLUTION: County-level volumes (annual reports); facility listings (directories)
FRESHNESS: Volume reports annual (2023 latest); mill directory stale (2017)
ACCESS: free PDF downloads | COST: free
LIMITS: Volumes not published per named mill; directory 9 years old; no coordinates in PDFs (geocoding needed)

## Wisconsin DNR — Forest Products Industry Listings / Mill Map (plus Michigan DNR analog)
URL: https://dnr.wisconsin.gov/topic/forestbusinesses/industries
WHAT: Mapping tool of Wisconsin primary mills (sawmills, plywood/veneer, pulp, firewood processors) filterable by location, species, products, with results downloadable. Michigan DNR runs a similar 'Michigan Primary Wood Producing Mills' ArcGIS web experience (item 4a0251c99db743e4ad3d55a667a60bb3). Bonus: USFS Region 2 publishes 'Colorado Forest Products Facilities' feature service with capacities (item ac8b8544841d47b38b75ac78cc3656d4).
RESOLUTION: Facility points, statewide
FRESHNESS: Actively maintained web tools; exact cadences unpublished
ACCESS: free web map with filtered download (WI); ArcGIS REST endpoints queryable (MI, CO) | COST: free
LIMITS: WI DNR states the list 'is not inclusive' (built from outreach, voluntary); capacity mostly absent except the small Colorado census

## Wood2Energy database (US Endowment for Forestry & Communities / Ecostrat)
URL: https://wood2energy.org/
WHAT: Geospatial database of North American wood-to-energy conversion facilities — pellet mills, biomass electric/thermal, on-site cogen at sawmills and pulp mills — with facility type, size, capacity, operational status layers. Relaunched July 2024 in partnership with Ecostrat (usendowment.org/wood2energy-org-website-revitalized-via-new-partnership/).
RESOLUTION: Facility points, US + Canada
FRESHNESS: Relaunched/updated 2024
ACCESS: interactive tool only (JS map; page returned no static content to a plain fetch); bulk download unconfirmed | COST: free
LIMITS: Energy facilities only — captures pellet/biomass demand for residues, not sawmill log demand; export capability and update cadence unverified

## OpenStreetMap sawmill features
URL: https://taginfo.openstreetmap.org/tags/craft=sawmill
WHAT: Crowdsourced sawmill features: craft=sawmill (10,152 objects worldwide; only 572 inside the US per live Overpass query against area 3600148838) and industrial=sawmill (3,646 worldwide). Extractable via Overpass API or Geofabrik extracts.
RESOLUTION: Points/polygons, exact locations where mapped
FRESHNESS: Continuously edited, but US sawmill tagging is sparse and uneven
ACCESS: free (ODbL) via Overpass API / planet extracts | COST: free
LIMITS: Covers well under a quarter of the US sawmill universe; no capacity, ownership, or status attributes; ODbL share-alike license constrains commercial merging

## Forisk North American Forest Industry Capacity Database (commercial benchmark, for contrast)
URL: https://forisk.com/product/north-american-forest-industry-capacity-database/
WHAT: Location, capacity, current wood use, and products for 2,350+ North American wood-using mills — the de facto commercial standard for exactly the mill layer this project needs.
RESOLUTION: Facility points with capacity, North America
FRESHNESS: Continuously updated (quarterly cadence typical)
ACCESS: commercial | COST: subscription (pricing not published; typically thousands of USD/yr)
LIMITS: Paid and license-restricted; included here only to mark what the free stack cannot replicate (consistent capacity + operating status)

## KEY FACTS (mills-open)
- There is NO current, free, national mill-location point dataset from the federal government. The USDA Forest Service Southern Research Station 'U.S. Wood-using Mill Locations' dataset (points for all primary wood processors in the continental US) is orphaned: its home page https://www.srs.fs.usda.gov/econ/data/mills/ now 302-redirects to a generic FIA tools page, and the FRAMES metadata record (frames.gov/catalog/7731, last touched March 2024) only links to that dead URL — it hosts no files itself.
- Mill-level Timber Products Output (TPO) survey data is explicitly confidential: FIA surveys every active primary mill annually (since 2019) for location, roundwood receipts by product/species and wood origin, but publishes only county/state aggregates, and breaks out a mill type only when >=3 facilities of that type exist in the state (stated on the USFS NRUM program page, research.fs.usda.gov/programs/nrum). So the federal government HAS the exact mill+receipts data this project wants, but will not release it at facility level.
- The demand-side companion data IS free: NRUM/TPO county-level xlsx downloads (roundwood receipts, mill residue, logging residue, fuelwood) are 'the most disaggregated state and county level data publicly available' — this is usable as county-resolution mill demand / wood flow, just not as mill points.
- EPA Facility Registry Service is the best free, current, national point source: national CSV/ESRI-geodatabase/KML downloads with lat/lon + NAICS codes (filter 321113 sawmills, 3211xx primary wood), geodatabase updated weekly (KML/CSV vintage Aug 1, 2026). Hard limitation: FRS only contains facilities of 'environmental interest' (permits/reports), so small dry mills without air/water permits are missing, NAICS fields are often stale or absent, and closed facilities linger — significant cleaning/dedup required.
- Census County Business Patterns (latest vintage 2023) gives county x NAICS establishment counts by employment-size class — the right tool for validating completeness of any assembled mill list, but it has no coordinates and the Census API now rejects keyless requests ('A valid key must be included with each data API request', verified 2026-08-07); full CSVs remain freely downloadable from census.gov.
- The South is the best-covered region for free mill points: the Primary Forest Products Network (primary.forestproductslocator.org, run by Southern Group of State Foresters + USDA FS + Southern Regional Extension Forestry) lists primary mills with address, coordinates, mill type, species, and has an export function; Georgia's Forestry Commission additionally publishes a live ArcGIS feature service with 193 primary wood-using facilities (queryable REST endpoint, modified Jan 2025); Alabama has a GIS web-app directory refreshed by a 2019 survey plus a PDF county listing.
- State coverage is a patchwork with big holes: Wisconsin and Michigan DNRs run live mill map tools (Wisconsin's allows filtered download); Oregon has a searchable OSU-maintained directory (orforestdirectory.com) but no bulk file; Washington is a data desert — the biennial WA DNR Mill Survey was last published for 2016 and is 'on indefinite hold' since COVID; Maine publishes annual county-level wood-processor volume reports (2023 report published June 2025) but its sawmill directory dates to 2017.
- OpenStreetMap is unusable as a primary source: only 572 craft=sawmill features exist inside the United States (live Overpass query) versus ~10,152 worldwide, against a US sawmill universe in the low thousands (CBP NAICS 321113); tags carry no capacity or status attributes.
- Wood2Energy.org (US Endowment for Forestry & Communities + Ecostrat, relaunched July 2024) covers wood-to-ENERGY facilities (pellet mills, biomass power, on-site cogen) with facility type/size/capacity/status in an interactive map — useful for the residual/pellet demand slice, not for sawmills; the site is JS-only (returned empty to a plain fetch) and bulk download availability is unconfirmed.
- Feasibility implication: a free national mill layer must be STITCHED — southern SREF locator + state DNR/forestry feature services + EPA FRS NAICS-filtered points, validated against CBP county counts — and will still lack consistent capacity and operating-status fields; capacity essentially only exists in commercial products (e.g., Forisk's North American Forest Industry Capacity Database, ~2,350+ mills with location, capacity, wood use, status).
## OPEN QUESTIONS (mills-open)
- Can the frozen national SRS wood-using-mills files (per-state .xls + GIS coverages, vintage ~1999-2010) still be recovered via the Internet Archive or by direct request to FIA/SRS? (web.archive.org fetches were blocked in this research environment; search engines still index files like srs.fs.usda.gov/econ/data/mills/mills_nc.xls)
- Will the Forest Service release a mill LIST (names/locations only, no receipts) on request, since locations alone were historically public even though TPO receipts are confidential?
- Does the SREF Primary Forest Products Network cover all 13 southern states, what is its true update cadence, and does its export produce a full structured file (it shows 'Recent Updates: 100 mills' with no dates)?
- What is the exact national establishment count for NAICS 321113 / 3211xx in CBP 2023 (needs a free Census API key or the CSV pull) — required to quantify the coverage gap of any assembled layer?
- Does Wood2Energy allow bulk export, and how much sawmill (vs pellet/power) overlap does it contain? The JS-only site could not be inspected without a browser session.
- What fraction of US sawmills actually appear in EPA FRS under a 3211xx NAICS code? (Requires downloading the national CSV and cross-tabulating against CBP counts — a cheap, high-value next test.)

# DOMAIN: commercial
## Forisk North American Forest Industry Capacity Database ("Mill Capacity Database")
URL: https://forisk.com/product/north-american-forest-industry-capacity-database/
WHAT: 2,350+ wood-using mills in the US and Canada across 10 mill types (softwood sawmills, hardwood sawmills, plywood/veneer, OSB, engineered wood products, mass timber, chip mills, pulp/paper, wood pellets, wood panels). Per-mill attributes: mill name, company/owner, city/county/state, coordinates, mill type, operational status, species, end use, certification status, production capacity, and CURRENT WOOD CONSUMPTION (the direct demand-side input for wood-basket supply/demand work). Subscription tier adds historical capacity back to 2015, ownership timelines, and announced/planned capacity changes and greenfield builds over the next 2 years by firm, mill type, and geography.
RESOLUTION: Individual facility with lat/long coordinates; capacity history annual since 2015; 2-year forward pipeline of announced changes
FRESHNESS: Online platform updated daily/real-time as Forisk's team confirms announcements (online platform launched July 10, 2024 per press release)
ACCESS: Commercial: annual subscription (online platform with WebGIS mapping, tabular AND spatial APIs for PowerBI/ESRI, Excel/CSV download) or one-time 'Snapshot' purchase (current capacity only, no history or announced changes), available per-region or full North America | COST: Quote-only (contact Nick DiLuzio, ndiluzio@forisk.com); discounted if bundled with Forisk Research Quarterly; no public price found anywhere
LIMITS: Price not public; Snapshot tier omits history and announced expansions/closures; wood consumption figures are Forisk estimates, not reported data; no cost-of-production or mill-level output/production actuals

## FEA (Forest Economic Advisors) Sawmill Profiles
URL: https://getfea.com/publication/sawmill-profiles
WHAT: Softwood-lumber-specific capacity database: capacity and operating status for ~800 active North American softwood sawmills (search-indexed text on getfea.com cites 800+ active / 1,400 total mills including closed ones), in both MBF and cubic meters. Per mill: mill type, ownership, location, operating status, productive and rated capacity. Includes 5 years of mill-level history and a 3-year mill-level capacity FORECAST, quarterly tables of new mills/expansions/closures/temporary curtailments, top-30 producer rankings, state/province summaries. Optional GIS add-on delivers ready-to-import shapefiles.
RESOLUTION: Individual mill; quarterly vintage; 5-yr history + 3-yr forecast
FRESHNESS: Quarterly since 2016 (biannual before that); published continuously since 1995
ACCESS: Commercial annual subscription, delivered in Excel with quarterly updates; GIS shapefile add-on extra; contact sales@getfea.com / mrobertson@getfea.com | COST: Quote-only. Public anchor: Natural Resources Canada paid C$22,849 (2015-16) and C$24,173 (2016-17) for FEA 'electronic subscriptions and publications' bundles (search.open.canada.ca contract records), likely covering multiple FEA services
LIMITS: Softwood sawmills only — no hardwood mills, pulp, panels, or pellets; no wood-consumption estimates per mill; no coordinates by default (GIS add-on required); quarterly rather than real-time

## Fastmarkets (RISI) Mill Intelligence / Mill Asset Database
URL: https://www.fastmarkets.com/products/forecasting-analysis/forest-products/mill-data-and-costs/
WHAT: Global forest-products asset platform: ~4,500 assets, 5,000+ pulp/paper/wood mills, cost and profit estimates for ~2,000 mills and 4,000 machines, capacity reports with 1-2 year forecasts including new capacity and planned closures. Core strength is pulp/paper (machinery-level detail, fiber/energy/chemical consumption, cash-cost benchmarking via Analytical Cornerstone). Lumber coverage is a smaller add-on: cost benchmarking covers 'over 400 selected active lumber wood products mills' in North America per Fastmarkets' own help pages (help.fastmarkets.com), plus North American bioenergy plants.
RESOLUTION: Individual mill and machine level; annual capacity history + 1-2 yr forecast
FRESHNESS: Update cadence not disclosed on public pages
ACCESS: Commercial subscription platform (Asset Database, Capacity Reports, Cost Benchmarking, Index Builder); quote-only | COST: Quote-only; RISI-heritage packages are typically five-figure enterprise subscriptions (unverified — no public price found)
LIMITS: Lumber/sawmill coverage (~400 selected mills) is far from a census of US sawmills — pulp/paper is the core product; wood-consumption/procurement footprint per sawmill not the focus

## ResourceWise: Fisher International FisherSolve + Forest2Market SilvaStat360
URL: https://www.resourcewise.com/platforms/fishersolve
WHAT: FisherSolve: asset-level database of essentially all pulp and paper mills worldwide producing >45 tonnes/day, with mass-energy-balance cost-of-production modeling; pulp/paper ONLY — no sawmill capacity census. SilvaStat360 (Forest2Market heritage, https://www.resourcewise.com/silvastat360): delivered wood raw-material TRANSACTION data (stumpage, cut-skid-load, freight, margin components) built from millions of actual invoices; provides mill-to-mill delivered-price benchmarking for wood-consuming facilities in covered regions (US South especially), forest inventory, and wood demand context — this is the strongest commercial source for actual wood FLOW/cost into mills, not for a mill capacity census. ResourceWise also acquired Wood Resources International (March 2022).
RESOLUTION: FisherSolve: mill/machine level, quarterly updates. SilvaStat360: transaction-level, aggregated to mill/market area
FRESHNESS: FisherSolve updated quarterly (per Holmen's description of the product); SilvaStat360 fed by ongoing transactions
ACCESS: Commercial subscription platforms; participation in Forest2Market benchmarks often requires contributing your own transaction data | COST: Quote-only; enterprise pricing
LIMITS: Neither product is a sawmill capacity database: FisherSolve excludes wood products mills; SilvaStat360's granular delivered-price data is strongest in the US South and benchmark access is tied to data contribution

## Wood Resources International / Wood Resource Quarterly (now ResourceWise)
URL: https://www.resourcewise.com/press/resourcewise-acquires-wood-resources-international
WHAT: Quarterly global PRICE and trade reports: sawlog, wood chip, lumber, and pellet prices for 20+ countries with 25+ years of history. It is a market-price publication, NOT a mill database — no facility-level capacity or location data.
RESOLUTION: Country/region price series, quarterly
FRESHNESS: Quarterly since the late 1980s
ACCESS: Commercial subscription (now sold through ResourceWise) | COST: Quote-only; historically low four figures per year for the quarterly report (unverified)
LIMITS: No mill-level data at all — relevant only as a price/flow context layer, not for the mill map

## FEA Lumber Service (context: FEA's market-level companion)
URL: https://getfea.com/publication/lumber-service
WHAT: Monthly Lumber Advisor + quarterly forecast: North American lumber consumption, production, shipments, orders, capacity, trade, and prices with Excel data tables — market-level (not mill-level) demand/flow context that pairs with Sawmill Profiles
RESOLUTION: Regional/North America aggregate, monthly + quarterly
FRESHNESS: Monthly/quarterly
ACCESS: Commercial subscription, quote-only (sales@getfea.com) | COST: free: no; quote-only
LIMITS: Aggregate only; no facility records

## KEY FACTS (commercial)
- Two commercial databases dominate North American mill capacity: Forisk's Mill Capacity Database (2,350+ mills, ALL primary wood processor types, US+Canada, daily-updated online platform since July 2024, tabular and spatial/ESRI APIs, per-mill wood consumption estimates) and FEA's Sawmill Profiles (softwood sawmills only, ~800 active mills, quarterly Excel + optional GIS shapefiles, published since 1995).
- For softwood LUMBER capacity specifically, FEA Sawmill Profiles is the long-standing reference — getfea.com markets it as the only up-to-date source of mill-level capacity for North America's softwood lumber industry, with 5 years of history and a 3-year mill-level forecast. For a map of ALL primary wood processors with wood-demand estimates, Forisk is the better single fit: it is the only product of the group that publishes per-mill current wood consumption plus a 2-year pipeline of announced expansions/closures/greenfields, and it ships spatial APIs designed for exactly the wood-basket mapping use case described.
- Both flagship products are quote-only. No public prices exist for Forisk (contact ndiluzio@forisk.com; discounts if bundled with Forisk Research Quarterly; cheaper one-time 'Snapshot' available per region without history/announcements). Best public price anchor: Natural Resources Canada paid C$22,849-C$24,173/yr (2015-2017) for FEA electronic subscription bundles, suggesting individual services in the low five figures CAD or below; expect roughly $5k-$25k/yr per product as a planning range (estimate, unverified).
- Fastmarkets (RISI) and ResourceWise/Fisher (FisherSolve) are pulp-and-paper-centric: FisherSolve covers essentially all pulp/paper mills >45 t/day globally (quarterly updates) but no sawmills; Fastmarkets covers only ~400 selected active North American lumber/wood-products mills in its cost benchmarking versus ~2,700 pulp/paper mills. Neither is a US sawmill census.
- ResourceWise's Forest2Market/SilvaStat360 is the standout commercial source for the FLOW side of the project — transaction-level delivered wood prices and cost components (stumpage, cut-skid-load, freight) benchmarked mill-to-mill, strongest in the US South — but benchmark participation is typically tied to contributing transaction data, and it is not a capacity database.
- Wood Resources International (acquired by ResourceWise, effective March 31 2022) publishes quarterly global sawlog/chip/lumber/pellet PRICE series for 20+ countries; useful price context only, no mill-level data.
- Forisk's own published aggregate (Top-10 lumber producers post, 2025): North American softwood lumber capacity fell about 2% from 74 to 73 BBF in 2025 — an example of the capacity-trend layer the database supports.
- Feasibility implication: a defensible national mill map with demand attributes is buyable off the shelf (Forisk subscription or cheaper Snapshot for the map layer; FEA GIS add-on as a softwood-lumber cross-check), but per-mill wood consumption is modeled/estimated by the vendors, not reported — actual mill-level procurement volumes are confidential everywhere, so supply-demand discrepancy analysis will rest on vendor capacity/consumption estimates plus separate timber-supply data.
## OPEN QUESTIONS (commercial)
- Exact pricing for Forisk (subscription vs regional Snapshot) and FEA Sawmill Profiles (+GIS add-on) — both require sales quotes; a short call to ndiluzio@forisk.com and sales@getfea.com would pin down the budget line.
- Forisk licensing terms for derived/published maps: can subscription or Snapshot data be displayed in a client-facing or public map product, or is it internal-use only?
- How Forisk's per-mill 'current wood consumption' is estimated (capacity x utilization assumptions?) and its error bars — this drives the credibility of any oversubscription calculation.
- Whether FEA's GIS add-on includes coordinates for all ~800 active mills or only a subset, and how its capacity numbers reconcile with Forisk's (the two vendors' totals are known to differ).
- Whether Fastmarkets' ~400 North American lumber mill records add anything (cost curves, profitability) worth their enterprise price for this use case.

# DOMAIN: activity-flows
## Oregon ODF FERNS Notifications (ArcGIS REST service)
URL: https://gis.odf.oregon.gov/ags1/rest/services/Public/FERNSNotifications/MapServer
WHAT: Point/line/polygon geometries of Notifications of Operation/Application of Permit (NOAP) submitted to Oregon Dept. of Forestry before conducting forest operations (harvests, spraying, road work), with a subset of operation attributes, organized as separate layers per year 2020-2026 plus all-years aggregate layers.
RESOLUTION: Operation-unit polygons/lines/points (parcel-scale); layers split by calendar year 2020-2026; service in EPSG:3857.
FRESHNESS: Live service reflecting current-year notifications (2026 layer present); notifications filed before operations begin
ACCESS: free download / API — public ArcGIS MapServer and FeatureServer (queryable, GeoJSON/JSON export, 2,000 records per query so paging required) | COST: free
LIMITS: Notifications are statements of intent, not confirmation that harvest occurred or when; only a subset of attributes exposed; volume/species not included; history in the public service starts at 2020.

## Washington DNR Forest Practices Applications (FPA) GIS
URL: https://gis.dnr.wa.gov/site2/rest/services/Public_Forest_Practices/WADNR_PUBLIC_FP_FPA/MapServer
WHAT: Polygon layers of timber-harvest Forest Practices Applications statewide: active harvest by classification, all harvest by decision/status, currently under review, expired last 10 years, alternate plans, hydraulic projects, plus related tables for landowners, operators, and timber owners.
RESOLUTION: Application-level harvest-unit polygons, statewide WA; EPSG:3857 on the REST service
FRESHNESS: Maintained operational system (FPAs are live permits); explicit refresh schedule not documented on the service page
ACCESS: free download / API — WA DNR GIS Open Data portal (shapefile, file geodatabase, KML) and public ArcGIS REST MapServer (JSON/GeoJSON/PBF, 1,000 records/query) | COST: free
LIMITS: A dedicated 'FPA - Not Digitized (last 10 years)' layer confirms some applications lack digitized geometry; approval does not pin down actual harvest date; no volume removed. Public REST service caps at 1,000 records/query.

## CAL FIRE Forest Practice GIS — Timber Harvesting Plans (THPs) and Working Forest Harvest Notices
URL: https://gis.data.cnra.ca.gov/ (search CALFIRE-Forestry, e.g. 'CAL FIRE Timber Harvesting Plans All TA83'); metadata: https://map.dfg.ca.gov/metadata/ds0816.html; system: https://www.fire.ca.gov/what-we-do/natural-resource-management/forest-practice/caltrees
WHAT: Spatial data for California timber harvest permitting on non-federal land: THP boundaries (current + historical, >4 million acres of timberland), Working Forest Management Plans/Harvest Notices (2020-present), emergency notices; attributes include silviculture, yarding, new road construction. Documents live in the public CalTREES permitting system.
RESOLUTION: Harvest-plan polygons; statewide non-federal timberland; California Teale Albers NAD83 (TA83)
FRESHNESS: Datasets maintained by CAL FIRE Forest Practice GIS (fpgis@fire.ca.gov); harvest-notice datasets cover 2020-present; explicit refresh cadence not stated on pages visited
ACCESS: free download — CNRA GIS Open Data portal (CALFIRE-Forestry group) and data.ca.gov in shapefile, CSV, GeoJSON, KML, file geodatabase, GeoPackage; CalTREES web portal for plan documents | COST: free
LIMITS: THPs are multi-year permits — approval year ≠ harvest year; some CNRA dataset landing pages 404/moved (portal churn); federal (USFS) land harvests excluded since THPs apply only to non-federal land.

## Maine Forest Operations Notifications (FON) / FOResT
URL: https://www.maine.gov/dacf/mfs/rules_regs/fons.html and https://www.maine.gov/dacf/mfs/rules_regs/fons_maps.html
WHAT: Mandatory notifications for timber harvesting in Maine filed through the online Forest Online Resource Tool (FOResT); each FON includes a location map; Maine Forest Service publishes FON maps by municipality/unorganized territory.
RESOLUTION: Operation-level locations tied to municipality maps; statewide Maine
FRESHNESS: Ongoing filings (FONs required before operating)
ACCESS: interactive tool only for the public-facing part (map viewer/PDF maps); a bulk public GIS download was not confirmed in this research | COST: free
LIMITS: Public geodata access is much weaker than OR/WA/CA — appears to be maps and the FOResT portal rather than an open FeatureServer; needs direct follow-up with Maine Forest Service for bulk data.

## USFS FACTS Timber Harvests (Enterprise Data Warehouse feature layer)
URL: https://data.fs.usda.gov/geodata/edw/datasets.php?xmlKeyword=Timber+Harvests and https://data-usfs.hub.arcgis.com/datasets/usfs::timber-harvests-feature-layer/about
WHAT: Polygons of planned and accomplished timber-harvest treatment areas on National Forest System land, reported through the Forest Service Activity Tracking System (FACTS); companion 'Activity FACTS Common Attributes' layers cover other treatment types.
RESOLUTION: Activity/treatment-unit polygons, national coverage of NFS lands; attributes include treatment type and acres
FRESHNESS: Refreshed frequently from EDW (dataset page showed 'last refreshed July 10, 2026')
ACCESS: free download / API — FSGeodata Clearinghouse (ESRI file geodatabase, shapefile) and data-usfs.hub.arcgis.com (GeoJSON, CSV, KML, shapefile, ArcGIS GeoService REST) | COST: free
LIMITS: Explicitly incomplete: spatial recording of harvest activities was historically not required and is self-reported by units, so the layer 'does not contain all timber harvest activities'; covers federal NFS land only; no sale volume in the spatial layer.

## USFS Cut & Sold reports and Periodic Timber Sale Accomplishment Reports (PTSAR)
URL: https://www.fs.usda.gov/forestmanagement/products/cut-sold/index.shtml and https://www.fs.usda.gov/forestmanagement/products/ptsar/index.shtml
WHAT: Tabular volumes and values of forest products sold and harvested from National Forests (from the Automated Timber Sale Accounting system), and official timber-volume-sold accomplishment reports by program category with sale pipeline status (advertisement/bid/award).
RESOLUTION: Forest- and region-level tables (not spatial); quarterly and fiscal-year; PTSAR fiscal-year summaries back to FY1989, quarterly from FY2012
FRESHNESS: Quarterly
ACCESS: free download — spreadsheets/PDFs on fs.usda.gov | COST: free
LIMITS: No geometry — must be joined to forest boundaries; sold ≠ harvested timing; product categories aggregated.

## Hansen Global Forest Change v1.12 (2000-2024)
URL: https://storage.googleapis.com/earthenginepartners-hansen/GFC-2024-v1.12/download.html
WHAT: Global 30 m Landsat-based forest cover and change: treecover2000, gain (2000-2012), lossyear (annual stand-replacement loss 2001-2024), datamask, plus reference composites; loss defined as change from forest to non-forest state.
RESOLUTION: ~30 m (1 arc-second) pixels; annual loss-year attribution; 10x10-degree GeoTIFF tiles
FRESHNESS: Annual version releases; v1.12 covers loss through 2024
ACCESS: free download (GeoTIFF tiles from Google Cloud Storage) and Google Earth Engine | COST: free
LIMITS: No cause attribution — harvest is not separated from fire, wind, or conversion (requires masking with fire perimeters/ownership); authors warn not to make definitive area estimates from pixel counts; inter-annual comparability affected by sensor/algorithm changes; ~1-year latency.

## LANDFIRE Annual Disturbance
URL: https://www.landfire.gov/disturbance/annualdisturbance
WHAT: National annual disturbance raster combining agency-contributed 'Event' polygons in 18 classes (explicitly including harvest) with Harmonized Landsat Sentinel-2 change detection reviewed by image analysts; part of the LANDFIRE product suite (LF 2023 was the first single-year annual update; LF 2025 in progress).
RESOLUTION: 30 m raster, CONUS+AK+HI; satellite-detected changes ≥4.5 ha (11 acres); contributed fire/treatment events as small as 80 m²
FRESHNESS: Moving to annual cadence with reduced latency; 'Limited' and 'Preliminary' annual disturbance products added to cut lag; 2023 product released, roughly 1-2 year latency
ACCESS: free download — landfire.gov data distribution and USGS Science Data Catalog | COST: free
LIMITS: Harvest class completeness depends on contributed event data (strong on federal land, weak on private land where no agency reports events); 4.5 ha minimum for purely satellite-detected change; cause labels partly modeled.

## USFS Landscape Change Monitoring System (LCMS)
URL: https://research.fs.usda.gov/rmrs/products/dataandtools/landscape-change-monitoring-system-lcms and https://apps.fs.usda.gov/lcms-viewer/
WHAT: Annual 30 m maps of change (fast loss, slow loss, gain, stable), land cover (14 classes) and land use (6 classes) for CONUS and other US areas, produced from a Landsat + Sentinel-2 model ensemble (LandTrendr, CCDC); fast loss captures stand-clearing events such as harvest, fire, wind.
RESOLUTION: 30 m, annual, 1985 to most recent full growing season
FRESHNESS: Recreated annually for the full 1985-present time series
ACCESS: free download / API — LCMS Data Explorer (apps.fs.usda.gov/lcms-viewer), FSGeodata raster gateway, ArcGIS image services, Google Earth Engine catalog | COST: free
LIMITS: Fast loss is not cause-attributed to harvest specifically (fire and hydrologic change included); model-based probabilities, not permit records; ~1 year latency.

## NASA OPERA DIST-ALERT (Land Surface Disturbance Alert from HLS)
URL: https://www.earthdata.nasa.gov/data/catalog/lpcloud-opera-l3-dist-alert-hls-v1-1
WHAT: Near-real-time vegetation disturbance alerts (19 layers: status, anomaly magnitude, confidence, date, duration) derived from Harmonized Landsat Sentinel-2, detecting vegetation-cover decrease per pixel — the practical near-real-time harvest-activity signal for the US since Sentinel-based GLAD/RADD alerts are tropics-only.
RESOLUTION: 30 m, global (all US), per-pixel updates every 2-4 days (cloud permitting)
FRESHNESS: Operational production since March 2024; record back-processed to January 2023; near-real-time cadence
ACCESS: free download / API — NASA Earthdata (LP DAAC cloud) and AWS Open Data registry | COST: free
LIMITS: Detects any vegetation loss (crops, drought stress, fire) — harvest must be inferred by masking to forest and filtering by anomaly magnitude/duration; short historical record (2023+); tile-based HLS granules require processing pipeline.

## USFS Timber Products Output (TPO) / National Resource Use Monitoring (NRUM)
URL: https://research.fs.usda.gov/programs/nrum ; downloads: https://research.fs.usda.gov/products/dataandtools/national-resource-use-monitoring-data-downloads ; tool: https://research.fs.usda.gov/products/dataandtools/timber-products-output-tpo-interactive-reporting-tool
WHAT: Annual census/sample survey of primary wood-processing mills collecting mill location, roundwood volume received by product (sawlogs, veneer, pulpwood), species, geographic origin of the wood, and mill residue generation/use; published as county- and state-level estimates of timber product harvest, logging residue, and other removals. Access via TPO Interactive Reporting Tool, One-Click Factsheets, and NRUM Data Downloads (xlsx), described by USFS as 'the most disaggregated state and county level data publicly available'.
RESOLUTION: County of harvest (volume harvested by county, product, species group); mill data aggregated to state/mill-type with a 3-facility minimum disclosure rule
FRESHNESS: Annual survey nationwide since 2019 (frequency varied by region before); published estimates lag roughly 1-2 years; interactive tool currently only covers states processed with the newest methodology
ACCESS: free download (xlsx) + interactive web tools | COST: free
LIMITS: Mill-level data is confidential by law — NRUM states: 'Individual mill information is strictly confidential. By law, we do not release mill-identifying information to anyone.' The county-of-harvest -> specific-mill flow matrix is therefore never published; public flow output is aggregated (e.g., state-level wood flow analyses). Survey nonresponse is imputed.

## USFS state Wood Flow Analysis reports (TPO-based)
URL: https://research.fs.usda.gov/treesearch/80576
WHAT: Short annual state-level resource updates (e.g., 2024 Florida, 2021-2023 North Carolina, 2023 South Carolina, 2024 Mississippi) summarizing roundwood production and cross-border movement (imports/exports of roundwood between states) from TPO mill surveys.
RESOLUTION: State-level flows (in/out of state), county/state production; 4-page PDF format
FRESHNESS: Annual, ~1-2 year lag (2024 FL analysis published 2026)
ACCESS: free download — USFS Treesearch PDFs | COST: free
LIMITS: Flows only at state aggregation — no county-to-county or county-to-mill matrix; only some states have current reports.

## FHWA/BTS Freight Analysis Framework Version 5 (FAF5)
URL: https://ops.fhwa.dot.gov/freight/freight_analysis/faf/ ; https://www.bts.gov/faf ; county-level: https://www.bts.gov/faf/county
WHAT: Modeled origin-destination freight flows (tons, value, ton-miles) by commodity (2-digit SCTG, including SCTG 25 logs and SCTG 26 wood products) and mode among 132 domestic FAF zones (CFS areas: metro areas, remainder-of-state, whole states) plus international gateways; base year 2017, annual estimates, and forecasts to 2050. FAF5.7 (June 2025, rev. 5.7.1 Aug 2025) adds final 2023 and preliminary 2024 estimates. BTS also publishes experimental FAF5 county-level estimates.
RESOLUTION: 132 FAF zones OD pairs (sub-state); experimental county-level version; annual
FRESHNESS: Annual estimate updates (final 2023 + preliminary 2024 as of mid-2025 releases)
ACCESS: free download — CSV database at bts.gov/faf and faf.ornl.gov, plus data tabulation/visualization tools | COST: free
LIMITS: Modeled, benchmarked to the 5-yearly CFS (2017 base) — not observed shipments; SCTG 25/26 aggregate many products (logs vs chips vs lumber not fully separable); zone geography too coarse to isolate a single mill's woodshed; county product is explicitly experimental.

## Census Commodity Flow Survey (CFS) 2022
URL: https://www.census.gov/cfs and https://www.census.gov/data/tables/2022/econ/cfs/aff-2022.html
WHAT: Shipper survey (~165,000 establishments in mining, manufacturing, wholesale, auxiliaries) of domestic shipments: commodity (SCTG, incl. 26 wood products), origin/destination, value, weight, mode. 2022 final tables released June 26, 2025; Public Use Microdata Sample released January 28, 2026; subarea (experimental) estimates also published.
RESOLUTION: Nation, census regions/divisions, states, and CFS areas (metro-level); microdata (PUMS) at shipment level with disclosure protections
FRESHNESS: Quinquennial (every 5 years, economic census years); 2022 is latest
ACCESS: free download — census.gov/cfs tables (XLS/CSV/PDF) and PUMS | COST: free
LIMITS: 5-year cadence; sampling error at fine commodity-by-geography cells; industry scope centered on mining/manufacturing/wholesale so forestry/logging establishment shipments (stump-to-mill log movements) are largely out of scope — FAF models those gaps.

## STB Carload Waybill Sample — Public Use File
URL: https://www.stb.gov/reports-data/waybill/
WHAT: Stratified sample of rail carload waybills from all carriers terminating ≥4,500 revenue carloads/year; commodity detail includes lumber and wood products (STCC 24); public use files annually 1996-2024 with reference guides from 2008.
RESOLUTION: Shipment-record sample; public file geography and revenue are masked/aggregated relative to the confidential file (confidential file has origin/termination station detail)
FRESHNESS: Annual (2024 file available)
ACCESS: free download (zip) for public use file; confidential file restricted to railroads, federal agencies, states, and approved users under a 1-year confidentiality agreement with mandatory data return/destruction | COST: free (public file)
LIMITS: Rail only (misses the dominant truck mode for logs and much lumber); sample expansion needed; public file's geographic/revenue masking limits fine OD work — mill-level rail flows require the confidential file, which cannot be retained.

## USITC DataWeb + Census 'USA Trade Online: Reimagined' (lumber trade data)
URL: https://dataweb.usitc.gov/ ; https://www.census.gov/newsroom/press-releases/2026/usa-trade-online-data-tool.html
WHAT: Official US import/export statistics at 10-digit HTS detail — softwood lumber under HTS 4407.11 etc. (Canada AD/CVD subject imports ~$5.8B in the 2017 investigation) — by partner country and US customs district/port; Census launched 'USA Trade Online: Reimagined' in March 2026 and decommissioned the legacy platform June 30, 2026 (same data, no account required).
RESOLUTION: HTS-10 commodity x country x US customs district (and port for some series), monthly
FRESHNESS: Monthly, ~5-6 week lag
ACCESS: free — dataweb.usitc.gov (free registration, API available) and the new Census USA Trade Online tool | COST: free
LIMITS: Customs districts are coarse entry points, not final destinations — a mill-region demand signal needs modeling; DataWeb main page is JS-only (scripted scraping harder than the API); Canadian province-of-origin detail requires Statistics Canada data rather than US sources.

## TimberMart-South (TMS)
URL: https://timbermart-south.com/ and https://timbermart-south.com/resources/state-stumpage-prices/
WHAT: Quarterly stumpage and delivered timber prices (pine/hardwood sawtimber, chip-n-saw, pulpwood), biomass prices, and logging rates for the 11 US South states (AL, AR, FL, GA, LA, MS, NC, SC, TN, TX, VA), published since 1976; regional price tightness is the demand-side signal for southern wood baskets.
RESOLUTION: State and sub-state market regions within each of 11 states; quarterly
FRESHNESS: Quarterly reports plus annual review; current
ACCESS: commercial subscription (contact tmart@timbermart-south.com / 706-247-7660 for pricing); free public state-wide average summaries on the website; some historical series resold via university extensions | COST: commercial; pricing on request (not published)
LIMITS: US South only; reported prices are survey-based averages, not transactions; sub-state regions are broad; redistribution restricted by license.

## Random Lengths (Fastmarkets) lumber price reporting
URL: https://www.fastmarkets.com/forest-products/random-lengths-weekly-report/ and https://www.fastmarkets.com/commodity-prices/random-lengths-framing-lumber-composite-price-fp-lbr-1185
WHAT: Weekly price assessments for 1,600+ softwood lumber, plywood, OSB and other wood product items across all North American producing regions, plus 14-15-item composite indices (Framing Lumber Composite = weighted average of 15 key prices, $/MBF) — the standard benchmark for regional lumber (output-side) price differentials.
RESOLUTION: Product x producing region (e.g., SPF western/eastern, Southern Pine zones, Coast, Inland); weekly, monthly composites
FRESHNESS: Weekly; current
ACCESS: commercial subscription via Fastmarkets (Random Lengths Weekly Report); headline composites widely quoted in free market commentary | COST: commercial (order-of-magnitude: hundreds to low thousands USD/yr per seat; exact pricing via Fastmarkets sales)
LIMITS: Prices are for lumber outputs, not stumpage/logs — reveals mill-margin and regional demand tightness, not woodshed supply directly; licensing restricts redistribution/derived display of price values.

## KEY FACTS (activity-flows)
- Parcel-level 'active harvest' geodata from state permit/notification systems is confirmed and freely downloadable via public ArcGIS services for the three Pacific states: Oregon FERNS (per-year layers 2020-2026), Washington DNR FPAs (incl. an 'Active Harvest by Classification' layer), and California CAL FIRE THPs/harvest notices — all polygon-level and machine-readable.
- No equivalent public permit-geodata layer was found for the US South (the largest softwood basket); Maine has mandatory Forest Operations Notifications but only map/portal access, and states like Idaho/Montana expose state-land timber sales rather than all-lands notifications. Southern harvest activity must therefore come from satellite detection plus TPO county statistics. (Per-state verification of the remaining ~44 states is still needed.)
- Permit/notification data measures intent, not execution: FERNS notifications and CA THPs are filed before operations and can span multiple years, so they need pairing with satellite change detection to date actual harvests.
- USFS FACTS Timber Harvests polygons (free, refreshed frequently, national) are explicitly incomplete because spatial reporting is self-reported and was historically optional; Cut & Sold/PTSAR give quarterly volumes but only at forest level with no geometry.
- For satellite harvest detection in the US: Hansen GFC v1.12 gives 30 m annual loss through 2024 but with no cause attribution and a warning against pixel-count area estimates; LANDFIRE Annual Disturbance has an explicit 'harvest' event class but depends on agency-contributed events (weak on private land, 4.5 ha satellite-detection minimum); USFS LCMS gives annual 30 m fast-loss 1985-present; NASA OPERA DIST-ALERT is the only near-real-time (2-4 day, 30 m) option covering the US (operational March 2024, record from Jan 2023) — GLAD/RADD Sentinel alerts are tropics-only.
- TPO/NRUM is the authoritative harvest-to-mill dataset, but mill-level records are confidential by statute — USFS states 'By law, we do not release mill-identifying information to anyone' — so the county-to-mill flow matrix can never be obtained publicly; the public ceiling is county-of-harvest volumes by product/species (NRUM Data Downloads xlsx, described by USFS as the most disaggregated public data) plus state-level wood-flow-analysis PDFs (FL, NC, SC, MS).
- TPO mill surveys became annual nationwide only in 2019; the Interactive Reporting Tool currently covers only states processed with the newest methodology, and estimates lag roughly 1-2 years.
- FAF5 is the best free wood-commodity OD flow source: tons/value by SCTG commodity (25 logs, 26 wood products) among 132 FAF zones, with final-2023/preliminary-2024 annual estimates released mid-2025 (FAF5.7/5.7.1) and an experimental county-level product — but it is modeled from the 2017 CFS base, not observed shipments.
- The 2022 Commodity Flow Survey (released June 26, 2025; PUMS January 28, 2026) underpins FAF but runs only every 5 years, and its establishment scope largely excludes forestry/logging shippers, so stump-to-mill log movements are modeled rather than surveyed.
- STB Carload Waybill public-use files (1996-2024, free) cover rail lumber shipments only with masked geography; station-level detail sits in the confidential file, which requires an approved user class, a 1-year agreement, and return/destruction of the data — impractical as a product backbone.
- US lumber import/export data (incl. Canadian softwood under HTS 4407.11) is free and monthly at HTS-10 x country x customs district via USITC DataWeb (API) and the new 'USA Trade Online: Reimagined' (legacy platform decommissioned June 30, 2026) — good for border/port inflow pressure, but districts don't map to mill-level destinations.
- Price benchmarks that reveal regional tightness are commercial: TimberMart-South (quarterly stumpage/delivered prices, 11 southern states with sub-state regions, pricing on request) and Random Lengths/Fastmarkets (weekly, 1,600+ lumber/panel items, 15-price Framing Lumber Composite); both restrict redistribution, so a public-facing map could show derived indicators but not raw prices.
- Feasibility implication: a nationally consistent 'active operations' layer is only achievable by fusing heterogeneous signals — permit polygons where they exist (OR/WA/CA + scattered states), FACTS on federal land, and 30 m satellite change detection (Hansen/LCMS annual + OPERA DIST-ALERT near-real-time) with cause filtering everywhere else; flow ground truth tops out at county-of-harvest (TPO) and FAF-zone OD estimates, so mill-level woodshed supply/demand must be modeled (e.g., haul-distance sheds around mills), not observed.
## OPEN QUESTIONS (activity-flows)
- Complete state-by-state inventory: which of the other ~44 states publish any harvest notification/intent-to-cut geodata (e.g., NH intent-to-cut, NY 480-a, WI/MN/MI state-land sales, VA/GA voluntary harvest notifications)? Only OR/WA/CA/ME were verified this session.
- Can Maine Forest Operations Notification geodata be obtained in bulk (shapefile/REST) from Maine Forest Service, or is it viewer/PDF only?
- Exact update cadence of the WA DNR FPA open-data layers and the CAL FIRE THP datasets (not documented on the service pages visited).
- Exact geographic granularity of the STB public-use waybill file (BEA-area level per reference guide?) — needs a read of the 2024 Waybill Reference Guide PDF.
- Which states are currently included in the TPO Interactive Reporting Tool / NRUM Data Downloads under the new methodology, and the exact latest data year per state.
- Whether FAF5 experimental county-level estimates are reliable enough for SCTG 25/26 (small flows may be suppressed or noisy) — needs the BTS technical report (bts.gov blocks automated fetch; 403).
- Timber Mart-South subscription pricing and license terms for derived/aggregated display in a commercial map product (pricing only available by contacting TMS); same question for Fastmarkets/Random Lengths.
- Whether commercial mill databases (e.g., Forisk North American Industry Capacity DB, ResourceWise/Fisher International) license mill-level capacity + estimated woodshed data that would substitute for confidential TPO mill records — out of this slice but load-bearing for the supply-demand model.
- Northern/Lake States wood flow reporting equivalents (NRS TPO cadence) — southern states have current wood-flow PDFs; northern coverage recency unverified.

# DOMAIN: precedents
## Forisk blog: Local Timber Supply and Growth-to-Drain in the U.S. South
URL: https://forisk.com/local-timber-supply-and-growth-to-drain-in-the-u-s-south/
WHAT: The closest published analog to the target analysis: county-level pine growth-to-drain heat maps for the US South, built from FIA growth/removals projected to 2024/2029 plus Forisk's mill capacity database, with mill demand spread over counties via assumed procurement distances. Reports South average pine GTD of 1.4 (2024) falling to 1.2 (2029), with locally tight baskets (north FL, south GA).
RESOLUTION: County; US South; annual-ish blog updates
FRESHNESS: post covers 2024 data with 2029 projections
ACCESS: free download | COST: free (blog); underlying database commercial
LIMITS: Method is only sketched publicly - procurement-distance assumptions and demand allocation are proprietary; FIA input is a rolling 5-year sample; recent mill openings/closures (27 openings, 11 closures cited) create churn the static map misses.

## Forisk: Considerations When Using the Growth-to-Drain Ratio (pitfalls post)
URL: https://forisk.com/considerations-when-using-the-growth-to-drain-ratio-to-assess-forest-sustainability-in-local-wood-baskets/
WHAT: Practitioner caveats on the core supply-demand metric: GTD 'by itself provides little insight regarding the ability to support new wood-using facilities over time'; recommends tracking net growth over time by species, product, and forest owner type instead of a snapshot ratio.
RESOLUTION: Conceptual/methodological (wood-basket scale)
FRESHNESS: evergreen methodology post
ACCESS: free download | COST: free
LIMITS: Qualitative guidance only; no reproducible algorithm or data published.

## Forisk North American Mill Capacity Database (product page)
URL: https://forisk.com/product/north-american-forest-industry-capacity-database/
WHAT: Commercial benchmark for the demand side: 2,350+ wood-using mills across 10 mill types (sawmills, pulp/paper, OSB, mass timber, pellets) with name, company, coordinates, status, species, end use, capacity history since 2015, projections through 2028, and - critically - 'current wood use' distinct from capacity.
RESOLUTION: Individual mill (point coordinates); North America
FRESHNESS: online system updated daily
ACCESS: commercial (annual subscription or one-time snapshot) | COST: contact for quote (ndiluzio@forisk.com)
LIMITS: Paid and contact-priced; wood-use figures are Forisk estimates, not reported consumption (true consumption is confidential); companion Forisk blog 'Mill Capacity Defines Market Potential' (https://forisk.com/mill-capacity-defines-market-potential/) warns capacity is a ceiling with local/seasonal utilization variance.

## USFS National Resource Use Monitoring (NRUM) / Timber Products Output program
URL: https://research.fs.usda.gov/programs/nrum
WHAT: The federal demand-side survey behind nearly all US timber supply-demand studies: annual (since 2019) survey of primary wood processors collecting roundwood received by product, species, and geographic (county) origin plus mill residues. Companion TPO Interactive Reporting Tool (Tableau) at https://research.fs.usda.gov/products/dataandtools/timber-products-output-tpo-interactive-reporting-tool serves estimates of timber products, logging/mill residue, and other removals.
RESOLUTION: County and state aggregates; annual since 2019 (periodic before)
FRESHNESS: annual survey; Tableau tool being populated state-by-state
ACCESS: free download / interactive Tableau tool | COST: free
LIMITS: Hard confidentiality wall: 'Individual mill information is strictly confidential. By law, we do not release mill-identifying information'; mill-type breakouts require >=3 facilities of that type in the state; Tableau tool currently covers only states processed with the newest methodology; item nonresponse is a documented quality issue (Forest Science 2023, https://academic.oup.com/forestscience/article/69/3/321/7050925).

## SRTS - SubRegional Timber Supply model (SOFAC, NC State / Abt et al.)
URL: https://research.cnr.ncsu.edu/sofac/
WHAT: The workhorse academic supply-demand-price projection model for the US South: bio-economic model coupling FIA inventory (age class, forest type, owner) with product demand projections and supply/demand elasticities, solving annual harvest equilibria by subregion. Basis of the Southern Forest Resource Assessment, Southern Forest Futures, and Prestemon & Abt 'The Southern Timber Market to 2040' (https://www.srs.fs.usda.gov/pubs/ja/ja_prestemon007.pdf).
RESOLUTION: Subregional (multi-county survey units) within states; 1-year time steps
FRESHNESS: actively maintained by SOFAC; applied in studies through the 2020s
ACCESS: free download - open source | COST: free (code at https://github.com/NCState-SOFAC/SubRegionalTimberSupply)
LIMITS: Works on FIA survey-unit geography, not mill-centered baskets; demand is exogenous (needs mill capacity/consumption input); elasticity assumptions drive results; primarily calibrated for the South.

## Anderson, Germain & Bevilacqua 2011, 'GIS-based spatial analysis of sawmill wood procurement' (Journal of Forestry 109(1):34-42) + companion NE procurement survey
URL: https://research.fs.usda.gov/treesearch/37484
WHAT: The key empirical woodshed study: mail survey of 783 sawmills around the Northern Forest; 273 mills drew their actual woodshed (boundary enclosing the closest 90% of annual log volume); 280 nonrespondent woodsheds modeled from mill characteristics; GIS overlay produced procurement-pressure (basket overlap) maps. Companion paper 'Variation and trends in sawmill wood procurement in the Northeastern US' found 90% of 2005 roundwood came from within 30-70 miles, with reach to 200+ miles (https://www.researchgate.net/publication/238598329; project page https://nsrcforest.org/project/sawmill-wood-procurement-northern-forest).
RESOLUTION: Individual mill woodshed polygons; Northeastern US; 2005-2006 survey data
FRESHNESS: one-time study (published 2011); no updates
ACCESS: free download (USFS Treesearch) | COST: free
LIMITS: Self-reported woodsheds with acknowledged boundary uncertainty (sensitivity analyses run); ~50% of woodsheds were modeled, not observed; Northern Forest only; now 20 years old.

## Parajuli et al. 2023, 'Assessing interstate softwood roundwood trade in the southern US: a gravity trade model approach' (Canadian Journal of Forest Research)
URL: https://cdnsciencepub.com/doi/abs/10.1139/cjfr-2022-0217
WHAT: Gravity-model prior art for the FLOW component: models interstate softwood sawlog and pulpwood flows across 13 southern states using biennial TPO state-to-state flow panels 2011-2019; finds importer GDP, exporter/importer production, importer consumption, distance, and the ELD trucking mandate significantly shape flows.
RESOLUTION: State-to-state flows, biennial 2011-2019
FRESHNESS: published 2023; data through 2019
ACCESS: commercial (journal paywall; abstract free) | COST: journal article fee unless institutional access
LIMITS: Direct fetch returned HTTP 403 (details from abstract/search only); state-level flows are far coarser than mill baskets; depends on TPO flow tables which lag and are aggregated for confidentiality.

## MSU FERM Lab Woodshed Maps (Lake States)
URL: https://www.canr.msu.edu/FERM/Tools/Woodshed-Maps/
WHAT: Existing public interactive analog of the target tool: ArcGIS Experience maps of primary-product inventory (e.g., pulpwood tons) available around every pulp/paper facility in the Lake States at incremental one-way haul times of 10-360 minutes; documents that most pulpwood is available within 120 minutes one-way (pulpwood hauls farther than other products). Pulpwood data page: https://www.canr.msu.edu/FERM/Tools/Woodshed-Maps/Inventory-data-for-Woodsheds/pulpwood
RESOLUTION: Drive-time bands (10-360 min) around individual facilities; Lake States region
FRESHNESS: recent (uses current FIA-era inventory); cadence not stated
ACCESS: free interactive tool (ArcGIS Experience) | COST: free
LIMITS: Lake States and pulp/paper focus only; landing pages document neither the exact inventory vintage nor demand-side (consumption) data - it maps availability, not supply-demand balance.

## Texas A&M Forest Service - Southern Timber Supply Analysis (TexasForestInfo)
URL: https://tfsweb.tamu.edu/southern-timber-supply-analysis-data-wrangling/
WHAT: Free web app that generates a wood-basket report for any user-chosen point in the 13 southern states at 50/75/100-mile radii: timberland area by forest type, live/pulpwood/sawtimber volume and weight, and growth vs removals (growth-drain), explicitly pitched for mill siting ('prevents mills being built in areas that are not sustainable'). Mill overlay comes from the Primary Forest Products Network (SGSF/USFS/SREF partnership; mill map at https://primary.forestproductslocator.org/mill-map).
RESOLUTION: User-defined 50/75/100-mile circles; FIA plot-based (~1 plot per 6,000 acres); 13 southern states
FRESHNESS: state FIA vintages 2016-2018 at time of the write-up; tied to FIA update cycle
ACCESS: free interactive tool (TexasForestInfo.com); FIA processed from Datamart via PostgreSQL/SQL Server | COST: free
LIMITS: South only; fixed radii rather than drive time; supply side only (no mill consumption/demand allocation, so no oversubscription metric); PFPN mill list is directory-quality (self-reported, no consumption data).

## USFS EVALIDator / FIADB API circle retrieval
URL: https://research.fs.usda.gov/products/dataandtools/evalidator-and-fiadb-api
WHAT: Free USFS API/web tool producing statistically valid FIA population estimates (area, volume, growth, removals, mortality) for a user-defined circle (lat/long + radius, e.g. 50 miles around a proposed mill) - the standard free building block for radius-based wood-basket supply estimates (usage documented at https://arbor-analytics.com/post/2023-10-25-using-r-and-python-to-get-forest-resource-data-through-the-evalidator-api/).
RESOLUTION: Any user-defined circle; estimates built from FIA plots (~1 per 6,000 acres), rolling multi-year evaluations
FRESHNESS: updated with each state FIA evaluation (annual panels, ~5-year rolling averages)
ACCESS: free API + web tool | COST: free
LIMITS: Sampling error grows fast for small radii/rare attributes; removals are total drain, not attributable to specific mills; no demand side.

## BioSAT - Biomass Site Assessment Tool (Univ. of Tennessee + USFS SRS)
URL: https://research.fs.usda.gov/treesearch/33370
WHAT: Prior art for cost-based (rather than distance-based) supply areas: web tool fusing spatial and economic data to produce geo-referenced marginal-cost (supply) curves of mill residues and logging residues for any demand point, using a trucking cost model and Timber Mart-South prices; ranked top-20 siting locations across 13 southern states within ~80-mile (128.8 km) hauls. Project page: https://agdatascience.tennessee.edu/research-biosat/
RESOLUTION: ZIP-code area (ZCTA) supply curves; southern US (later Kansas module)
FRESHNESS: built ~2009-2012; underlying prices (Timber Mart-South 2009) now dated
ACCESS: interactive tool only (biosat.net web tool; papers free on Treesearch) | COST: free
LIMITS: Residue/biomass focus, not sawtimber; economics frozen in ~2009 dollars; tool maintenance status uncertain - treat as method template, not live data.

## LURA - Land Use and Resource Allocation model (Latta et al. 2018, Forest Policy and Economics; commercialized by Forest Economic Advisors)
URL: https://www.sciencedirect.com/science/article/abs/pii/S1389934116304683
WHAT: Proof that a national mill-by-mill spatial equilibrium is buildable: simulates 2,300+ forest product facilities (11 intermediate, 13 final products) sourcing from 130,000+ FIA plots with plot-to-mill transport costs from fuel prices and locations, including inter-mill residue trade; FEA runs it commercially for timber supply outlooks (https://getfea.com/publication/timber-supply-dynamics).
RESOLUTION: Individual mill x individual FIA plot; conterminous US
FRESHNESS: model actively used by FEA through 2020s
ACCESS: commercial (FEA services); academic paper paywalled (abstract free) | COST: FEA subscription/consulting, contact for quote
LIMITS: Neither model code nor mill database is public; demand-side facility list is proprietary; validation of plot-to-mill assignments against actual (confidential) procurement is inherently impossible.

## Minnesota timber supply prior art: GEIS on Timber Harvesting + 10-year assessment + DNR Sustainable Timber Harvest Analysis
URL: https://files.dnr.state.mn.us/input/environmentalreview/keetac/draft_eis/reference_documents/mn_timber_harvest_geis_an_assessment_of_the_first_10_years.pdf
WHAT: The most exhaustive state supply-demand study ever done in the US: 1994 Generic EIS modeled statewide harvest scenarios of 4.0/4.9/7.0 million cords/yr against resource limits; the 10-year retrospective checked projections against actual harvest (peak 4.1M cords, never reached 4.9M). DNR's 2018 Sustainable Timber Harvest Analysis and annual 'Minnesota's Forest Resources' reports (https://files.dnr.state.mn.us/forestry/um/forest-resources-report-2022.pdf; strategy page https://www.dnr.state.mn.us/forestry/harvest-analysis/index.html) continue mill-consumption and harvest-level monitoring.
RESOLUTION: Statewide with covertype/ownership detail; scenario-based
FRESHNESS: GEIS 1994; assessment 2004; STHA 2018; forest resources report annual
ACCESS: free download (PDFs) | COST: free
LIMITS: Scenario/EIS framing rather than mill-basket geography; Minnesota-specific; demand side tracked via state mill surveys whose facility detail is not public.

## Timber Supply Outlook for Maine: 1995-2045 (Maine Forest Service, 1998)
URL: https://digitalmaine.com/for_docs/28/
WHAT: Classic state 50-year timber supply projection (Gadzik, Blanck & Caldwell) - the template later revisited by NEFA regional projections for NY/VT/NH/ME using FIA data (https://www.nefainfo.org/uploads/2/7/4/5/27453461/nefa_timber_supply_sendak.pdf) and by recent Maine SSP-scenario modeling (https://journals.plos.org/climate/article?id=10.1371/journal.pclm.0000018).
RESOLUTION: Statewide, 50-year horizon
FRESHNESS: 1998 (historical); successors 2003 (NEFA) and 2022 (PLOS Climate)
ACCESS: free download (public domain PDF, 1.4 MB) | COST: free
LIMITS: Dated; statewide aggregates only; no mill-level demand geography.

## USFS SRS state 'Timber Industry' Resource Bulletins (TPO-based state assessments)
URL: https://www.srs.fs.usda.gov/pubs/rb/rb_srs184.pdf
WHAT: The USFS GTR/RB prior-art series pairing mills and supply: per-state 'An Assessment of Timber Product Output and Use' bulletins (e.g., RB-SRS-184 Oklahoma, RB-SRS-156 North Carolina, RB-SRS-114 The South's Timber Industry) reporting mill counts, receipts, county-of-harvest removals, and cross-state (import/export) roundwood movement from TPO censuses.
RESOLUTION: County-of-harvest within state; historically ~2-year census cycle in the South
FRESHNESS: series largely pre-2020; superseded by annual national TPO and the Tableau tool
ACCESS: free download (SRS PDF library) | COST: free
LIMITS: Mills anonymized (confidentiality); publication lag of several years; older bulletins use inconsistent methodology vs the new national TPO design.

## NRDC/Dogwood Alliance Enviva sourcing maps (advocacy woodshed mapping)
URL: https://www.nrdc.org/bio/debbie-hammel/new-maps-show-souths-largest-wood-pellet-exporter-enviva-has-some-our-most
WHAT: Example of fixed-radius woodshed mapping in the pellet controversy: GIS overlays of forest types and sensitive ecosystems within a 75-mile radius of Enviva pellet mills, 75 miles being 'the distance generally considered to be economical for transporting logs for pellets'; related SELC white paper at https://www.selc.org/wp-content/uploads/2022/03/Biomass-White-Page.pdf.
RESOLUTION: 75-mile mill-centered circles; individual facilities in NC/VA/AL
FRESHNESS: 2015-2022 campaign materials
ACCESS: free download (maps embedded in reports) | COST: free
LIMITS: Advocacy framing; fixed radius unvalidated against actual procurement; ecological overlay, not volumetric supply-demand accounting.

## ResourceWise (Forest2Market) SilvaStat360
URL: https://www.resourcewise.com/silvastat360
WHAT: Commercial transaction-based alternative for demand/flow: BI platform with delivered wood price benchmarks built from millions of actual timber transactions, mill-to-mill cost benchmarking, product-log-frequency distributions, and forest inventory data - i.e., observed procurement economics rather than modeled baskets.
RESOLUTION: Mill and market-area level, US South strongest; transaction-level underlying data
FRESHNESS: continuously updated from participating-mill transactions
ACCESS: commercial subscription | COST: contact for quote
LIMITS: Benchmark participation model - richest data comes from mills that contribute their own transactions; coverage outside the South thinner; no public methodology or pricing.

## KEY FACTS (precedents)
- Mill-level wood consumption data from the USFS is confidential by design: the USFS National Resource Use Monitoring (NRUM/TPO) page states 'Individual mill information is strictly confidential. By law, we do not release mill-identifying information to anyone,' and data are published only aggregated to county/state, and only by mill type when at least 3 facilities of that type exist in the state (verified at https://research.fs.usda.gov/programs/nrum). Any mill-level consumption layer must therefore come from commercial vendors (Forisk, FEA, ResourceWise) or state mill directories.
- Forisk already produces essentially the target product commercially: county-level 'growth-to-drain' heat maps for the US South built from FIA growth/removals projections plus their proprietary Mill Capacity Database, with mill demand distributed to counties using ASSUMED procurement distances. Their 2024 finding: South-wide average pine growth-to-drain of 1.4 (oversupply), but with locally tight baskets in north Florida / south Georgia (verified at https://forisk.com/local-timber-supply-and-growth-to-drain-in-the-u-s-south/).
- Four wood-basket delineation methods appear in prior art: (1) fixed-radius buffers (50/75/100-mile in the Texas A&M tool; 75 miles is the conventional economical pellet/pulpwood haul used in NRDC/Dogwood Enviva maps), (2) drive-time buffers (MSU FERM Woodshed Maps use 10-360 minute one-way haul-time increments; most pulpwood moves within 120 minutes), (3) empirically surveyed woodsheds (Anderson & Germain: mills drew the boundary supplying 90% of annual log volume; 90% came from within 30-70 miles in the Northeast, with reach to 200+ miles), and (4) spatial-equilibrium/gravity models (LURA; CJFR 2023 interstate gravity trade model).
- The growth-to-drain (growth vs removals) ratio is the standard supply-demand balance metric, but Forisk itself warns it 'sends an incomplete message' by itself and recommends tracking net growth over time by species, product, and owner type instead of a single ratio (verified at https://forisk.com/considerations-when-using-the-growth-to-drain-ratio-to-assess-forest-sustainability-in-local-wood-baskets/). Product-level detail matters: chip-n-saw vs sawtimber vs pulpwood behave differently (SRTS literature).
- Documented pitfalls recur across all prior art: (a) mill capacity is not consumption - capacity is a ceiling and utilization varies locally and seasonally (Forisk 'Mill Capacity Defines Market Potential'); (b) woodsheds overlap and compete, so allocating demand to geography requires assumptions; (c) wood crosses basket and state boundaries - interstate roundwood flows in the South are significant and respond to distance, production, consumption, and even the electronic-logging-device mandate (CJFR gravity model paper); (d) FIA supply data is a rolling ~5-year sample (~1 plot per 6,000 acres), limiting temporal precision; (e) TPO mill-survey nonresponse is a documented data-quality problem (Forest Science 2023 item-nonresponse paper).
- Free proof-of-concept tools already exist for the supply side around a point: USFS EVALIDator/FIADB API supports 'circle retrieval' (FIA population estimates for any lat/long + radius, e.g. 50 miles around a proposed mill), and Texas A&M Forest Service's Southern Timber Supply Analysis generates 50/75/100-mile radius reports of area, volume, growth and removals for the 13 southern states, overlaid with mills from the free Primary Forest Products Network directory.
- An open-source supply-demand projection engine exists: the SubRegional Timber Supply (SRTS) model (Abt et al., NC State/SOFAC) is a bio-economic model that couples FIA inventory with demand/supply elasticities to project inventory, harvest, and price by subregion; code is public at https://github.com/NCState-SOFAC/SubRegionalTimberSupply. It underpins USFS assessments (Southern Forest Resource Assessment, Prestemon & Abt 'Southern Timber Market to 2040').
- Full national mill-plus-plot spatial equilibrium modeling has been demonstrated: the LURA model (Latta et al., Forest Policy and Economics 2018; now the commercial engine at Forest Economic Advisors) simulates 2,300+ forest product facilities and 130,000+ FIA plots with plot-to-mill transportation costs, including inter-mill residue trade - proving the concept is feasible but so far only in academic/commercial form.
- State-level timber supply assessments are established prior art with public methodology: Minnesota's 1994 GEIS on Timber Harvesting (4/4.9/7 million cord scenarios) plus its 10-year retrospective and the 2018 Sustainable Timber Harvest Analysis; Maine's 'Timber Supply Outlook for Maine: 1995-2045' (Maine Forest Service, 1998, free PDF); and USFS SRS per-state 'timber industry' Resource Bulletins built from TPO with county-of-harvest detail.
- The MSU Forest Economics and Resource Management Lab publishes an interactive ArcGIS 'Woodshed Maps' tool for the Lake States showing pulpwood availability at incremental haul times around every pulp/paper facility - the closest existing public analog to the user's envisioned product, but regional and pulpwood-focused (verified at https://www.canr.msu.edu/FERM/Tools/Woodshed-Maps/).
## OPEN QUESTIONS (precedents)
- Pricing of the commercial mill databases (Forisk North American Mill Capacity Database, FEA/LURA services, ResourceWise SilvaStat360) - all are contact-for-quote; whether a snapshot license fits this project's budget is unknown.
- Actual state coverage of the new TPO Interactive Reporting Tool (Tableau) - the page says only states processed with the newest methodology are included, 'more states will be added'; which states are missing today needs a hands-on check of the tool.
- How to allocate mill demand to counties without proprietary consumption data: what capacity-utilization assumptions are defensible per mill type (Forisk does this internally with assumed procurement distances but does not publish the allocation method).
- Whether the Anderson/Germain surveyed-woodshed data (273 mill-drawn woodshed maps, Northern Forest) or the MSU FERM Lake States layers are obtainable for reuse, and whether any equivalent exists for the South and West.
- Full text of two key methods papers was not reachable without subscription: the CJFR 2023 interstate gravity trade model (cdnsciencepub.com returned 403) and the LURA model paper (ScienceDirect abstract only) - interlibrary/author copies needed to replicate their specifications.
- Whether free mill directories (Primary Forest Products Network for the South; state directories like Georgia's and South Carolina's) can be stitched into a truly national mill layer, and how stale their capacity fields are - this overlaps with the mill-location slice of the research.

# GAP CHECK
- MISSING: Mill operating-status and closure tracking: state WARN Act notices plus trade-press trackers (Madison's Sawmill Curtailment Lookout, Woodworking Network, Lesprom, Forisk free blog) (https://madisonsreport.com/madisons-sawmill-curtailment-lookout-june-2026/): No researcher covered how to keep operating status current, yet 2024-2026 has seen a wave of closures/curtailments (Woodgrain filed an Oregon WARN notice July 1, 2025 to close Pilot Rock; Weyerhaeuser New Bern halt). WARN layoff notices are free, near-real-time, facility-named, published by every state; Madison's publishes a monthly curtailment lookout. Without this, the free stitched mill list (SREF + state services + EPA FRS, all lagging by years) overstates demand in exactly the baskets where mills just closed - the signal the project wants to detect.
- MISSING: Fastmarkets Random Lengths 'Big Book' directory (plus free historical USFS FPL 'Profile' softwood sawmill capacity reports, e.g. FPL-RP-608) (https://www.randomlengths.com/Product/Detail/the-big-book/): The commercial slice jumped straight from free sources to Forisk/FEA (est. $5k-25k/yr). The Big Book is the industry-standard annual directory (~3,479 company listings, personnel, mills, products) historically a few hundred dollars - a far cheaper near-census softwood mill list. Verified caveat: the randomlengths.com product page now 301-redirects to a generic Fastmarkets page, so current availability/price needs confirmation. Also missed: Madison's Sawmill Listings merged into Lumber Blue Book (23,000+ listings), and FPL 'Profile' PDFs give free mill-level capacity snapshots through the 2000s as a historical backbone.
- MISSING: Log and chip EXPORT data: USFS PNW 'Production, Prices, Employment, and Trade in Northwest Forest Industries 1958-2023' (log exports by NW customs district/species) plus Census/USITC HS 4403 (logs) and 4401 (chips) by customs district (https://research.fs.usda.gov/pnw/products/dataandtools/production-prices-employment-and-trade-northwest-forest-industries-1958): The trade research covered lumber imports (HTS 4407) but not roundwood leaving the country. Log exports are a demand node with no mill: PNW softwood log exports ran 1,892 MMBF in 2013, 572 MMBF in 2023 (Tables 26-27 of the PNW dataset, by customs district and destination), and East Coast hardwood log exports to Asia are significant. Ignoring export yards makes PNW and port-adjacent baskets look undersubscribed when they are not. Free, annual, but customs-district resolution only.
- MISSING: Private timberland ownership: USFS 'Forest ownership in the conterminous United States' 30 m raster (RDS-2020-0044, 8 classes incl. corporate, TIMO, REIT, family, tribal) + National Woodland Owner Survey (NWOS) + NCED conservation easements + PAD-US (https://www.fs.usda.gov/rds/archive/Catalog/RDS-2020-0044): Nobody covered who controls the wood. The free 30 m ownership raster (circa 2017, modeled from FIA plots and public boundaries, also an ArcGIS image service) splits each basket into federal/state/family/corporate/TIMO/REIT/tribal. NWOS (research.fs.usda.gov/programs/nwos) shows family owners hold ~36% of forestland, supplied ~42% of harvest through 2018, with declining harvest propensity - so raw FIA inventory materially overstates effective supply in family-dominated baskets. NCED/PAD-US identify reserved or easement-encumbered acres. Without an ownership discount the supply side of the discrepancy calculation is wrong in a spatially biased way (worst in Northeast/Lake States).
- MISSING: EIA Monthly Densified Biomass Fuel Report (Form EIA-63C) - pellet plant capacity and production (https://www.eia.gov/biofuels/biomass/): The only verified, free, monthly, facility-census demand source for the pellet sector: ~90 plants, 13.05 million tons US capacity (10.6M in the South), plants >=10,000 tons/yr report monthly. Pellet mills compete with pulp mills for the same pulpwood and with each other for sawmill residues; the researchers' only pellet source (Wood2Energy) has unverified download and cadence. Southern basket oversubscription is often a pulpwood/pellet phenomenon, not a sawtimber one.
- MISSING: Canada cross-border data: Statistics Canada CIMT plus Global Affairs 'Canada-US Softwood Lumber Exports Report' (open.canada.ca), and NAHB/Census state-level import analysis (https://open.canada.ca/data/en/dataset/ed049295-80d1-4b87-9b90-32d123e11c24): Findings flagged 'Canadian province detail requires Statistics Canada' but nobody researched it. Canada supplies ~71% of US softwood lumber imports (~30% of consumption is imported); combined AD/CVD plus Section 232 duties reached roughly 45% in late 2025, actively shifting demand toward US South mills and triggering BC curtailments. CIMT gives exports by province and HS code; Census state-of-destination data (NAHB analysis, Nov 2025) approximates where it lands. Also relevant for cross-border ROUNDWOOD: Maine-Quebec/NB log flows appear in Maine's Wood Processor Reports and CIMT HS 4403. A discrepancy map that ignores import penetration will misread lumber-market pressure on every basket.
- MISSING: Haul-cost economics: TimberMart-South Logging Rates report and stumpage-vs-delivered price spreads (the TMS finding was truncated mid-sentence in the inputs), plus drive-time isochrone modeling inputs (road network, EIA diesel) (https://timbermart-south.com/industry-reports/quarterly-price-reports/): TMS publishes quarterly delivered, stumpage, and logging (cut-and-haul) rates for 11 southern states (subscription; free statewide averages on the site). The stumpage/delivered spread and its local anomalies are the most direct observable evidence of an oversubscribed basket - arguably a better validation target than modeled supply/demand balances. Separately, no researcher addressed that procurement zones are drive-time/cost surfaces, not the straight-line circles EVALIDator conveniently offers; in the West, terrain makes a 75-mile crow-fly circle meaningless. Basket definition needs road-network isochrones and a $/loaded-mile assumption.
- MISSING: Non-USFS public timber sale programs: BLM Bureau-Wide Timber Data (quarterly contract/transaction reports) + BLM OR/WA harvest treatment GIS (harv_poly on gbp-blm-egis.hub.arcgis.com), state trust-land timber sale systems (WA DNR, ODF), and BIA/tribal timber (https://www.blm.gov/programs/natural-resources/forests-and-woodlands/timber-sales/bureau-wide-timber-data): The activity-flows slice covered USFS FACTS/Cut & Sold only. In western Oregon the BLM O&C lands (~2.6M acres) are a major sustained-yield supply, with quarterly sold/harvested volume reports and a downloadable harvest-treatments polygon layer; WA DNR and ODF state trust lands run their own sale systems. Omitting these understates public supply precisely in the western baskets where federal/state wood is the marginal log.
- MISSING: Georgia Timber Harvest Notifications (GFC ArcGIS hub) - and the broader fact it exposes (https://gatrees.org/forest-management-conservation/timber-harvest-notifications/): Georgia now runs a timber harvest notification system with an ArcGIS hub (ga-timber-harvest-notifications-gfcgis.hub.arcgis.com), but notifications are required only where county ordinances mandate them - and this is the BEST case in the South. The material point the findings never state: the nation's largest wood basket (US South) has essentially no statewide harvest-permit records, so the 'active timber operations' layer there can only come from remote sensing (LCMS/DIST-ALERT/Hansen) with modeled cause attribution, at 6-18 month lag for anything defensible.
- MISSING: Virginia Department of Forestry harvest inspection data (and similar scattered eastern-state programs, e.g. NY 480-a, Massachusetts Ch.132 cutting plans) (https://dof.virginia.gov/): The activity-flows slice implied notification data exists only in OR/WA/CA/ME. Virginia requires loggers to notify DOF of commercial harvests (water-quality law) and DOF tracks inspected harvest tracts; Massachusetts approves cutting plans; several other eastern states have partial programs. Worth an inventory pass before concluding the private-land activity layer is remote-sensing-only outside the four covered states.
## RISKS
- Basket geometry risk: the FIA circle-retrieval convenience (lat/lon + radius) will anchor the project to straight-line procurement circles, but real wood baskets are drive-time/haul-cost surfaces shaped by road networks, terrain, and trucking rates. In the Interior West a radius circle is analytically wrong, and overlapping baskets of competing mills require an allocation model (gravity or transport LP) that none of the six researchers scoped. This is a methods gap, not a data gap, and it drives the headline result.
- Staleness mismatch across layers: FIA state EVALIDs lag 1-10 years (worst in the West), TPO publishes 14-24 months late with some states stuck at 2018 (Michigan), free mill directories are undated, and closures happen monthly. A discrepancy computed from 2019 supply, 2021 demand, and a 2017 mill list will produce false hotspots. The plan needs an explicit per-layer vintage field and a currency-adjustment step (WARN/trade-press status overrides); no researcher flagged the cross-layer mismatch.
- Inventory is not supply: FIA timberland volume/growth must be discounted for ownership class (family-owner harvest propensity from NWOS), reserved and easement-encumbered land (PAD-US, NCED), physical accessibility (slope, distance to road), and public-land policy caps. Growth-minus-removals on raw timberland systematically overstates availability, with the bias concentrated in family-forest-dominated eastern baskets - the analysis will call baskets undersubscribed that are actually inaccessible.
- Product-class confusion: sawtimber, pulpwood, and residues are different markets drawing on overlapping fiber. A basket can be oversubscribed for pulpwood (pulp + pellet + OSB demand) while slack for sawtimber, and sawmill closures propagate to pulp/pellet mills through lost residue supply. The analysis must run separately by product class (TPO splits by product; FIA by diameter class) and model residue interdependency; the findings list the datasets but never state this design requirement.
- Trade-boundary distortion: log export yards (PNW, East Coast hardwood), cross-border roundwood flows (Maine-Quebec/NB, Great Lakes, PNW-BC), and the 2025-2026 duty regime on Canadian lumber (~45% combined) are actively re-routing both fiber and lumber. Coastal and border baskets cannot be assessed from domestic mill demand alone; conversely rising duties are pulling investment into the US South, making the 2-year announced-capacity pipeline (Forisk subscription tier only) more decision-relevant than any historical layer.
- Hardwood sector blind spot: FEA Sawmill Profiles and Random Lengths are softwood-only, Fastmarkets covers ~400 selected mills, and small hardwood sawmills frequently lack the environmental permits that put facilities in EPA FRS. The hardwood half of the mill universe (thousands of small mills, concentrated Appalachia/Lake States) will be the least complete layer in any stitched map, and no proposed source fixes it - CBP county counts are the only completeness check available.
- Vendor-estimate dependence at the core: even in the best (paid) scenario, per-mill wood consumption is a Forisk model estimate and mill-level receipts are statutorily confidential (7 U.S.C. 2276). The supply-demand discrepancy output can therefore never be validated mill-by-mill; validation has to come from independent market signals - local stumpage/delivered price anomalies (TimberMart-South and analogs), mill curtailment announcements, and TPO county aggregates. The feasibility assessment should reframe prices as the ground truth for 'oversubscribed', not just context.
## NOTES: Verification notes: all flagged sources were checked via live search/fetch on 2026-08-07. Confirmed: PNW log-export tables by customs district through 2023 (research.fs.usda.gov/pnw); RDS-2020-0044 ownership raster with TIMO/REIT classes plus ArcGIS image service (data-usfs.hub.arcgis.com item d4ef40c73bb74ac1bccab5e6ac0291ef); NWOS program page and the 36%-of-forestland / 42%-of-harvest family-forest figures; EIA-63C pellet report (~90 plants, 13.05M tons, monthly for plants >=10k tons/yr); Woodgrain Pilot Rock WARN-notice closure (July 2025); Madison's monthly Sawmill Curtailment Lookout; StatCan CIMT and open.canada.ca Canada-US Softwood Lumber Exports Report datasets; ~71% Canadian share of US lumber imports and ~45% combined duty rate (CRS R48781, NAHB Nov 2025); TimberMart-South logging-rates subscription products; BLM bureau-wide quarterly timber data and OR harvest-treatments GIS; Georgia Timber Harvest Notification hub (county-ordinance-driven). Unresolved: the Random Lengths Big Book product page 301-redirects to a generic Fastmarkets page, so its current price/availability under Fastmarkets needs a direct sales inquiry; the GA notifications hub landing page returned no dataset detail to a plain fetch, so its bulk-download depth is unconfirmed. Overall assessment: the six slices are strong on inventory (FIA), county demand aggregates (TPO), and mill points, but the missing pieces cluster around dynamics (status changes, trade shifts, announced capacity) and supply realism (ownership, accessibility, haul cost) - exactly the elements that turn a static map into a credible discrepancy detector.

# FACT CHECK
- [CONFIRMED] Mill-level TPO data is confidential: USFS publishes only county/state aggregates, breaks out a mill type only when >=3 facilities of that type exist in the state, and will not release mill-identifying information to anyone (claims 13, 24, 54).
  EVIDENCE: https://research.fs.usda.gov/programs/nrum — page states verbatim: 'Individual mill information is strictly confidential. By law, we do not release mill-identifying information to anyone, be they another government agency or a private citizen' and 'We aggregate data at county and state levels and only report by specific roundwood (mill) type when that mill type is represented by at least three processing facilities in the state.'
  CORRECTION: One nuance: the NRUM page says only 'by law' and does not itself cite Food Security Act sec. 1770 / 7 U.S.C. 2276. That statute is confirmed as the general USDA survey-confidentiality law (uscode.house.gov 7 USC 2276) and is cited by FIA for plot data, but I found no primary source explicitly tying 7 U.S.C. 2276 to the TPO mill survey — the 2026 Federal Register renewal notice for OMB 0596-0010 (govinfo.gov FR-2026-03-25, doc 2026-05815) cites only the RPA 1974 and Research Act 1978 authorities. Treat the exact statutory basis as plausible but unverified; the confidentiality practice itself is unambiguous.
- [CONFIRMED] The TPO questionnaire promises 'NO individual mill production data will be released' and includes an opt-out checkbox to withhold mill name/address from Regional/Statewide Industry directories and/or maps, meaning mill name/address/type are semi-public via directories while volumes are not (claims 13, 14, 16).
  EVIDENCE: https://www.reginfo.gov/public/do/DownloadDocument?objectID=68145100 — the official 'National Timber Product Output ROUNDWOOD RECEIVED FOR PROCESSING SURVEY' questionnaire (OMB No. 0596-0010). I downloaded the PDF and verified firsthand its title, OMB number, and the county-sourcing instruction ('Please place a check mark in each county you received wood from'); the search-engine-indexed text of the same reginfo.gov PDF contains the exact phrases 'NO individual mill production data will be released' and the instruction to check a box to withhold mill name and address from 'Regional/Statewide Industry' directories and/or maps. Burden per the 2026 FR renewal notice: 22 minutes average (5-50 min depending on form), slightly lower than the claimed ~30 min.
- [CONFIRMED] EVALIDator has a REST API: the FIADB-API exists at apps.fs.usda.gov/fiadb-api/ with 'fullreport' as the primary endpoint, is keyless, returns JSON/NJSON/XML/NXML/HTML/NHTML, and the docs page says it is under construction (claims 2, 4).
  EVIDENCE: https://apps.fs.usda.gov/fiadb-api/ — documents the FIADB-API with /fullreport as 'the primary FIA Phase 2 estimate access point,' a /fullreport/parameters/<name> helper endpoint, no API key in any example, outputFormat values HTML/NHTML/JSON/NJSON/XML/NXML, and the statement 'This page is under construction.' EVALIDator is described as a web interface whose selections 'are submitted to fullreport.'
  CORRECTION: Minor correction to claim 4: the docs page does NOT state there are no rate limits — rate limits are simply not mentioned at all. Absence of a documented limit is not a documented absence of limits; bulk-throughput risk stands.
- [CONFIRMED] EVALIDator supports circle retrievals — estimates for a circle defined by latitude, longitude, and radius (10-5,000 miles), and the fullreport API accepts lat/lon parameters, enabling programmatic timber-supply estimates around mill coordinates (claims 3, 59).
  EVIDENCE: https://apps.fs.usda.gov/fiadb-api/evalidator — interface includes a 'Circle retrieval' type with required fields Latitude (0-90 decimal degrees), Longitude (-180 to 0), and 'Radius* (Between 10 and 5000 in miles)', with estimate groups including area, tree volume, annual net growth, annual removals, annual mortality. https://apps.fs.usda.gov/fiadb-api/fullreport/parameters/lat confirms a 'lat' parameter (0.000-90.000) exists on the API side.
- [CONFIRMED] The USFS Southern Research Station 'U.S. Wood-using Mill Locations' dataset is orphaned: srs.fs.usda.gov/econ/data/mills/ now redirects to a generic FIA tools page, so no current free federal national mill-point dataset is available there (claim 23).
  EVIDENCE: https://www.srs.fs.usda.gov/econ/data/mills/ — verified live on 2026-08-07: returns 302 Found redirecting to https://www.fia.fs.usda.gov/tools-data/ (a generic FIA tools-and-data page), exactly as claimed. Note the broader negative ('NO current free national mill-location dataset exists anywhere federally') is inherently unprovable, but the specific evidence offered for it checks out.
- [CONFIRMED] The Primary Forest Products Network (primary.forestproductslocator.org), run by the Southern Group of State Foresters, USDA Forest Service, and Southern Regional Extension Forestry, is a free directory of primary mills searchable by map/list with wood type, mill category, state, and county filters (claim 28).
  EVIDENCE: https://primary.forestproductslocator.org/ — site confirms it is jointly supported by the Southern Group of State Foresters, USDA Forest Service, and Southern Regional Extension Forestry, and provides mill contact details via map or searchable list with filters for wood type, mill category, state, county, and company name.
  CORRECTION: The claimed 'export function' and per-mill coordinates were not visible on the homepage I fetched — plausible but unverified from this check; test the app directly before relying on bulk export.
- [CONFIRMED] Forisk's North American Forest Industry Capacity Database covers 2,350+ wood-using mills across the US and Canada (all primary processor types incl. sawmills, OSB, pulp, pellets, chip mills), with per-mill location/coordinates, capacity, current wood consumption, operational status, historic capacity since 2015, a 2-year pipeline of announced changes, daily-updated online platform, and tabular + spatial APIs (ESRI/PowerBI) (claims 32, 33, 34).
  EVIDENCE: https://forisk.com/product/north-american-forest-industry-capacity-database/ — product page confirms 'over 2,350 wood-using mills,' ten mill-type categories, five regions (US South/North/West, Canada East/West), per-mill attributes including coordinates, operational status, current wood consumption, production capacity, historical capacity since 2015, announced/planned changes, daily real-time updates, WebGIS, and 'Tabular and spatial APIs allow users to access the data via PowerBI, ESRI, and other analytics platforms.' Corroborated by the launch press release (prnewswire.com, 'Forisk Announces Launch of Innovative Online Mill Capacity Database').
- [CONFIRMED] Forisk pricing is quote-only (contact ndiluzio@forisk.com; discounts when bundled with Forisk Research Quarterly; cheaper one-time 'Snapshot' option exists), and the best public price anchor is NRCan's disclosed C$22,849-C$24,173/yr payments for FEA electronic subscriptions (claim 35).
  EVIDENCE: https://forisk.com/product/north-american-forest-industry-capacity-database/ — no public price listed; pricing via Nick DiLuzio (ndiluzio@forisk.com); both annual subscription and one-time 'Snapshot' purchase models exist; discounts when bundled with Forisk Research Quarterly. Canada's proactive-disclosure portal (search.open.canada.ca contract records) confirms a Forest Economic Advisors, LLC contract with Natural Resources Canada for 'electronic subscriptions and electronic publications' at C$24,173.10 (June 2016 - March 2017), plus a later C$10,137.64 FEA contract (Oct 2024).
  CORRECTION: The C$24,173 figure is verified; I did not separately verify the C$22,849 companion figure. The '$5k-$25k/yr per product' planning range remains an estimate, as the claim itself already flags.
- [CONFIRMED] Parcel-level harvest permit/notification geodata is public and machine-readable for OR, WA, and CA: Oregon FERNS notifications, Washington DNR Forest Practices Applications (including an 'Active Harvest by Classification' layer), and CAL FIRE Timber Harvesting Plans, all via public ArcGIS services with downloads (claim 41).
  EVIDENCE: Oregon: public FeatureServer at https://gis.odf.oregon.gov/ags1/rest/services/Public/FERNSNotifications/FeatureServer plus downloadable datasets on the ODF ArcGIS Hub (oregon-department-of-forestry-geo.hub.arcgis.com, FERNS Notifications points/lines/polygons by year). Washington: https://gis.dnr.wa.gov/site2/rest/services/Public_Forest_Practices/WADNR_PUBLIC_FP_FPA/MapServer includes an 'FPA - Active Harvest by Classification' layer, with shapefile/geodatabase/KML downloads via https://data-wadnr.opendata.arcgis.com/ (Forest Practices Applications dataset). California: CAL FIRE Timber Harvesting Plans FeatureServer (services1.arcgis.com/jUJYIo9tSA7EHvfZ/.../CAL_FIRE_Timber_Harvesting_Plans_All_WGS84) and the CNRA open-data Timber Harvest datasets (data.cnra.ca.gov) covering THPs, NTMPs, exemption notices, with shapefile/GeoJSON/KML/GDB downloads; THP layer covers plans approved in the past 15 years with a separate historical dataset.
- [CONFIRMED] FIA public plot coordinates are fuzzed (most within 0.5 mile, remainder up to 1 mile) and up to 20-25% of private plots are swapped; true coordinates require a Material Transfer Agreement whose approval 'takes several months' and may be denied, with FIA Spatial Data Services offering in-house overlays as the alternative, under Food Security Act authority 7 U.S.C. 2276 (claims 6, 7).
  EVIDENCE: https://research.fs.usda.gov/programs/fia/sds — states most coordinates are within one-half mile of actual, remainder up to 1 mile; cites 7 U.S.C. 2276 (as amended by P.L. 106-113); confirms access to true coordinates 'requires a legally binding agreement called a Material Transfer Agreement' with program-manager and station-director approval, that 'the approval process... will take several months and may not be approved,' and that SDS will instead 'perform the analysis and provide the derived data product without locations.'
  CORRECTION: Swapping rate per the SDS page is 'between 0 and 10 percent of the forested plots are randomly selected for swapping' with 'total swapping of between 0 and 25 percent' — i.e., 0-25% (up to 25%), not a floor of 20-25% as the claim's phrasing implies. Directionally the same feasibility conclusion (county-level estimates unaffected; sub-county precision limited).
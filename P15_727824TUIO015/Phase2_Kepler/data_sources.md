# Phase 2 — Data sources and honesty notes

## How the 13 spots were selected

Each spot in `flood_spots.csv` is a real named place in Coimbatore that a
published news report describes as waterlogged / flooded / submerged, or as
receiving routine monsoon pump deployment because it stagnates. No flood
incident was invented. Risk scores (1–5) are the student's *classification*
based on the severity/frequency described in the source (deaths, bus stuck,
underpass shut, repeated seasonal flooding, pump deployment), following the
college rubric in `P15_Project_Requirements.pdf` §6 Phase 2.

## Sources used (full URLs are also in `flood_spots.csv`, column `source_url`)

1. **Times of India, 7 Nov 2023** — “Experts roped in to solve waterlogging in
   underpasses”: expert team to study Avinashi Road flyover, Lanka Corner,
   North Coimbatore flyover, Kikani railover-bridge underpass, Kaleeswara Mill
   bridge and ARC railway bridge underpass; two deaths at Lanka Corner;
   Lanka Corner floods within ~25 minutes of 50 mm rain.
   https://timesofindia.indiatimes.com/city/coimbatore/experts-roped-in-to-solve-waterlogging-in-underpasses/articleshow/105026844.cms
2. **The Hindu, 2 Nov 2023** — man drowned at Lanka Corner underpass after
   about an hour of downpour.
   https://www.thehindu.com/news/cities/Coimbatore/aged-man-drowns-in-accumulated-rainwater-at-lanka-corner-underpass-after-downpour-in-coimbatore-city/article67488997.ece
3. **Times of India, 24 Oct 2024** — underpasses stayed dry after measures;
   describes ARC, North Coimbatore, Lanka Corner, Avinashi Road and Kikani
   drainage/pumping arrangements.
   https://timesofindia.indiatimes.com/city/coimbatore/coimbatore-prevents-waterlogging-effective-measures-keep-underpasses-dry-after-heavy-rain/article114518315.cms
4. **The Hindu, 13 Oct 2024** — heavy rain inundates underpasses: traffic
   disruption at Avinashi Road flyover, Kikani, Lanka Corner, Sivanandha
   Colony and North Coimbatore underpasses; bus stuck at Sivanandha Colony;
   Peelamedu/Ramanathapuram most affected; Podanur sewage flooding.
   https://www.thehindu.com/news/cities/Coimbatore/heavy-rains-inundate-underpasses-in-coimbatore/article68749811.ece
5. **The Hindu, 16 May 2024** — critical locations incl. Lanka Corner subway,
   Shastri Road and Sivananda Colony railway underpasses, Ukkadam flyover and
   Avinashi Road flyover subway flooded over previous monsoon seasons.
   https://www.thehindu.com/news/cities/Coimbatore/coimbatore-corporation-must-implement-pre-emptive-measures-ahead-of-heavy-rain-say-experts/article68182774.ece
6. **The New Indian Express, 19 May 2025** — subways/railway underpasses at ARC
   junction, Kanappa Nagar (Sanganoor Road) and Avinashi Road flyover
   completely submerged and shut; Singanallur among worst-affected areas.
   https://www.newindianexpress.com/states/tamil-nadu/2025/May/19/heavy-rains-throw-life-out-of-gear-in-coimbatore-2
7. **The Hindu, 10 Jun 2026** — monsoon preparation: pumps at Lanka Corner,
   Uppilipalayam flyover underpass, Kikani School underpass and Kaleeswara
   Mill underpass.
   https://www.thehindu.com/news/cities/Coimbatore/coimbatore-gets-ready-to-face-monsoon/article71085125.ece
8. **The Hindu, 18 Oct 2019** — GM Nagar, Ukkadam homes inundated; choked drains.
   https://www.thehindu.com/news/cities/Coimbatore/rain-hits-normal-life-in-coimbatore/article29739045.ece

## Coordinates — important limitation

`lat`/`lng` values are **landmark-approximate** (the named junction/bridge
area, roughly ±200–500 m). They were placed from knowledge of the named
Coimbatore landmarks and checked only to fall in the correct neighbourhood.
They are **not** surveyed portal coordinates and must be refined in
OpenStreetMap / Google Maps (right-click → copy lat,lng) before any real
installation. This is recorded in every row (`coordinate_accuracy` column)
so the map cannot be mistaken for survey-grade data.

## OpenStreetMap / Overpass (college Phase-2 steps 1–2)

The offline build sandbox could not query Overpass (network allow-list), so
no OSM tunnel GeoJSON is fabricated here. To obtain the genuine
`tunnel=yes` layer around Coimbatore:

1. Open https://overpass-turbo.eu → **Wizard** → search `tunnel=yes` with the
   map centred/zoomed on Coimbatore (≈ bbox 10.92–11.03, 76.94–77.03), or run:

   ```
   [out:json][timeout:60];
   ( way["tunnel"="yes"](10.92,76.94,11.03,77.03);
     relation["tunnel"="yes"](10.92,76.94,11.03,77.03); );
   out geom;
   ```

2. **Export → GeoJSON** → save as `osm_tunnels.geojson` in this folder.
3. Refine each `flood_spots.csv` coordinate on OSM, then re-run
   `python3 make_map.py` to regenerate the GeoJSON/PNG/HTML.

## Risk classification used

| Score | Label | Rule of thumb in this project |
|---|---|---|
| 5 | Very High | Deaths reported and/or repeated closure/submergence of a subway |
| 4 | High | Repeated waterlogging, pumps routinely deployed, expert-study/DPR list |
| 3 | Medium | Area/junction flooding reported; no named subway closure in sources used |
| 2 | Low | Drainage flooding reported at low point; weaker underpass-specific evidence |
| 1 | Very Low | (defined, no spot in this sample scored 1) |

Distribution in this sample: **5×3 spots, 4×6 spots, 3×3 spots, 2×1 spot, 1×0**
— skewed high because spots were *selected* for reported waterlogging.

# FloodAlert – Underpass Waterlogging Warning System (P15)

### Smart City Mini Project | 23IO601 – Smart Cities and Sustainable Technologies

**Tagline:** Stopping vehicles from driving into flooded underpasses during heavy rain.

| | |
|---|---|
| **Student** | HARI SELVA SUDHAN S |
| **Register Number** | 727824TUIO015 |
| **Institution** | Sri Krishna College of Technology, Coimbatore |
| **Department** | B.E. Computer Science and Engineering (IoT) |
| **Project ID / Duration** | P15 · 4 weeks · Individual |

---

## 1. Problem and idea in one paragraph

During heavy monsoon rain, underpasses and low points in Coimbatore (such as Lanka Corner and some railway
underbridges) can flood within minutes. News reports record two deaths at Lanka Corner in Nov 2023, a bus
trapped in the ARC/Sivanandha Colony underpass in Oct 2024, and the ARC, Kanappa Nagar and Avinashi Road
underpasses submerged and shut in May 2025. Drivers often cannot judge the depth ahead. FloodAlert measures
the water depth, warns at 15 cm, closes a barrier at 30 cm (with hysteresis), maps where Coimbatore's
flood-prone portals are, and simulates — with Eclipse SUMO — what closure and diversion cost in delay.

## 2. Headline executed results

| Result | Value | Source file |
|---|---|---|
| Phase 1 logic tests (dry/warning/critical/hysteresis/fail-safe) | **5/5 PASS** (host-side Python mirror of `sketch.ino`) | [floodalert_log.csv](P15_727824TUIO015/Phase1_Wokwi/floodalert_log.csv) |
| Phase 2 spots mapped | **13** news-sourced (risk 5×3, 4×6, 3×3, 2×1) | [flood_spots.csv](P15_727824TUIO015/Phase2_Kepler/flood_spots.csv) |
| SUMO Scenario A (open): avg travel / time loss | **42.87 s / 7.17 s**, 912 completed | [summary_metrics.csv](P15_727824TUIO015/Phase3_SUMO/summary_metrics.csv) |
| SUMO Scenario B (closed): avg travel / time loss | **95.75 s / 34.62 s**, 912 completed | [summary_metrics.csv](P15_727824TUIO015/Phase3_SUMO/summary_metrics.csv) |
| Closure cost | **+52.88 s/vehicle (+123.35%)**, route +306.9 m, 0 teleports | [Phase3 README](P15_727824TUIO015/Phase3_SUMO/README.md) |
| Indicative field unit cost | **₹13,662** incl. 10% contingency (estimate, not a quote) | [comparison.xlsx](P15_727824TUIO015/Phase4_Results/comparison.xlsx) |
| Final report | **11 pages** PDF + DOCX + 12-slide PPTX | [FloodAlert_Report.pdf](P15_727824TUIO015/Final_Report/FloodAlert_Report.pdf) |

## 3. Honest verification status — what is proved vs what you must still do in a browser

This repository does **not** claim browser/cloud steps that were not executed in the offline build sandbox.

| Deliverable | Status |
|---|---|
| **D1 Wokwi** — logic, thresholds, hysteresis, fail-safe | ✅ Executed & PASS via [test_logic.py](P15_727824TUIO015/Phase1_Wokwi/test_logic.py) (mirrors `sketch.ino` line-for-line) |
| D1 Wokwi — browser run, screenshot, share link | ⏳ **Manual (5 min):** follow [wokwi_link.txt](P15_727824TUIO015/Phase1_Wokwi/wokwi_link.txt), paste the real link there |
| **D2 kepler.gl** — dataset (13 spots), GeoJSON, offline PNG/HTML maps | ✅ Built & checked ([make_map.py](P15_727824TUIO015/Phase2_Kepler/make_map.py)) |
| D2 kepler.gl — native kepler export + OSM `tunnel=yes` layer | ⏳ **Manual:** exact steps in [Phase2 README](P15_727824TUIO015/Phase2_Kepler/README.md) / [data_sources.md](P15_727824TUIO015/Phase2_Kepler/data_sources.md) |
| **D3 SUMO** — Scenarios A & B, seed 42, 1800 s | ✅ **Actually executed** (Eclipse SUMO 1.29.0 headless); XML+CSV outputs committed |
| D3 SUMO — SUMO-GUI screenshots | ⏳ Manual: run `sumo-gui -c osm.sumocfg …`, screenshot into Phase3 `screenshots/` |
| **D4** results/charts/workbook | ✅ Generated from the files above ([Phase4 analysis.md](P15_727824TUIO015/Phase4_Results/analysis.md)) |
| **D5** report + presentation | ✅ PDF (11 pp) / DOCX / PPTX in [Final_Report](P15_727824TUIO015/Final_Report/README.md) |
| Site photos, field trial | ⏳ Manual / future work — none claimed |

Coordinates in Phase 2 are **landmark-approximate (±200–500 m)** and labelled so in every row; refine on
OpenStreetMap before any real installation. Generated diagrams are labelled “generated diagram”, never
presented as Wokwi/kepler.gl/SUMO-GUI screenshots.

## 4. System architecture

```text
HC-SR04 (300 cm above road) ──distance──► Arduino Uno ──► depth = 300 − distance
        SAFE     depth < 15 cm        green LED, barrier UP,   buzzer off
        WARNING  15 ≤ depth < 30 cm   amber LED, barrier UP
        CRITICAL depth ≥ 30 cm        red LED,   barrier DOWN, buzzer ON
        FAULT    sensor timeout       red LED,   barrier DOWN, buzzer ON  (fail-safe)
        Hysteresis: barrier reopens only when depth ≤ 25 cm
Serial CSV log (time_ms, depth_cm, distance_cm, state, barrier, buzzer, sensor_ok)
        │
        └─► Phase 2 risk map decides WHERE units go ─► Phase 3 SUMO prices the closure/diversion
```

## 5. Four phases

1. **Phase 1 — Wokwi IoT unit** ([folder](P15_727824TUIO015/Phase1_Wokwi/README.md)):
   `sketch.ino`, importable `diagram.json`, wiring table, executed logic test + `floodalert_log.csv`, figures.
2. **Phase 2 — kepler.gl mapping** ([folder](P15_727824TUIO015/Phase2_Kepler/README.md)):
   13 news-sourced Coimbatore spots with risk 1–5, reasons and sources; valid GeoJSON; offline PNG/HTML maps.
3. **Phase 3 — SUMO simulation** ([folder](P15_727824TUIO015/Phase3_SUMO/README.md)):
   schematic Lanka Corner grid; A (open) vs B (underpass edges closed both directions = `disallow="all"`);
   same demand (912 vehicles), seed 42, 1800 s; executed tripinfo/summary XML→CSV; `summary_metrics.csv`.
4. **Phase 4 — Results** ([folder](P15_727824TUIO015/Phase4_Results/analysis.md)):
   `results.csv`, `comparison.xlsx` (live formulas), `analysis.md`, 5 charts, cost estimate, validation report.

## 6. Folder structure (exact college structure)

```text
P15_FloodAlert_Underpass_Waterlogging_System/
├── README.md
└── P15_727824TUIO015/
    ├── Phase1_Wokwi/      sketch.ino · diagram.json · test_logic.py · floodalert_log.csv · screenshots/
    ├── Phase2_Kepler/     flood_spots.csv/.geojson · kepler_map.png/.html · make_map.py · data_sources.md
    ├── Phase3_SUMO/       scenario_A/ · scenario_B/ · build_network.py · analysis.py · summary_metrics.csv
    ├── Phase4_Results/    results.csv · comparison.xlsx · analysis.py/.md · charts/ · validate_project.py
    └── Final_Report/      FloodAlert_Report.pdf/.docx · FloodAlert_Presentation.pptx
                           P15_Project_Requirements.pdf  (original college PDF, unchanged)
```

## 7. Installation & execution

**Python parts (no SUMO/Wokwi needed):**

```bash
pip install matplotlib openpyxl          # charts + workbook (report rebuild also needs reportlab python-docx python-pptx)
python3 P15_727824TUIO015/Phase1_Wokwi/test_logic.py     # Phase 1 logic tests -> floodalert_log.csv
python3 P15_727824TUIO015/Phase2_Kepler/make_map.py      # Phase 2 GeoJSON/PNG/HTML from flood_spots.csv
python3 P15_727824TUIO015/Phase4_Results/analysis.py     # Phase 4 charts/results.xlsx/analysis.md
python3 P15_727824TUIO015/Phase4_Results/validate_project.py   # QA checks -> VALIDATION.md
```

**SUMO (Phase 3):** install Eclipse SUMO (`eclipse.dev/sumo`) or `pip install eclipse-sumo`, then:

```bash
python3 P15_727824TUIO015/Phase3_SUMO/build_network.py   # builds both networks + runs A and B (seed 42, 1800 s)
python3 P15_727824TUIO015/Phase3_SUMO/analysis.py         # XML->CSV + summary_metrics.csv + network diagram
```

Windows GUI variant (college PDF): in each scenario folder run
`sumo-gui -c osm.sumocfg --end 1800 --seed 42 --tripinfo-output A_tripinfo.xml --summary-output A_summary.xml`
(use `B_` in scenario_B), press ▶, and screenshot for D3.

**Wokwi (Phase 1, browser):** `wokwi.com/projects/new/arduino-uno` → paste `sketch.ino` →
paste `diagram.json` into the diagram tab → ▶ → move the HC-SR04 slider through the 4 tests in the
[Phase 1 README](P15_727824TUIO015/Phase1_Wokwi/README.md) → save/share → paste link into `wokwi_link.txt`.

**kepler.gl (Phase 2, browser):** `kepler.gl/demo` → Add Data To Map with `flood_spots.csv` →
Point layer coloured by `risk` → tooltip name/risk/reason/source → Share → Export Image (PNG) and
Export Map (HTML). Details in the [Phase 2 README](P15_727824TUIO015/Phase2_Kepler/README.md).

## 8. Deliverables D1–D5

| # | Deliverable | Location |
|---|---|---|
| D1 | Wokwi sketch + circuit + serial log (+ your saved link/screenshot) | [Phase1_Wokwi](P15_727824TUIO015/Phase1_Wokwi/README.md) |
| D2 | Flood spots CSV/GeoJSON + risk maps (PNG/HTML) | [Phase2_Kepler](P15_727824TUIO015/Phase2_Kepler/README.md) |
| D3 | SUMO scenario_A/scenario_B + metrics (+ your GUI screenshots) | [Phase3_SUMO](P15_727824TUIO015/Phase3_SUMO/README.md) |
| D4 | Results table, charts, Excel comparison | [Phase4_Results](P15_727824TUIO015/Phase4_Results/analysis.md) |
| D5 | Final report PDF/DOCX + presentation + viva prep | [Final_Report](P15_727824TUIO015/Final_Report/README.md) |

Submit as one ZIP named `P15_727824TUIO015.zip` via Google Classroom (college instruction).

## 9. Technologies

Arduino Uno on Wokwi · HC-SR04 · servo barrier · kepler.gl · OpenStreetMap/Overpass Turbo ·
Eclipse SUMO 1.29 · Python (matplotlib, openpyxl, ReportLab, python-docx/pptx) · Excel-compatible CSV/XLSX.

## 10. References (short — full list in the report)

College brief: [P15_Project_Requirements.pdf](P15_727824TUIO015/Final_Report/P15_Project_Requirements.pdf) ·
News sources per spot: [Phase2 data_sources.md](P15_727824TUIO015/Phase2_Kepler/data_sources.md) ·
Eclipse SUMO — https://eclipse.dev/sumo · kepler.gl — https://kepler.gl/demo ·
Wokwi — https://wokwi.com/arduino · Overpass Turbo — https://overpass-turbo.eu ·
Full references + AI-use declaration: [FloodAlert_Report.pdf](P15_727824TUIO015/Final_Report/FloodAlert_Report.pdf) (last pages).

---
*Simulation-stage smart-city mini project. Executed simulation/logic outputs are committed and labelled;
sample/approximate data (map coordinates, schematic SUMO geometry, indicative costs) is clearly marked as such.*

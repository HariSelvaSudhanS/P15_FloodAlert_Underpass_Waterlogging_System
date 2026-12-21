# FloodAlert (P15) — References

Full reference list with numbered citations [R1]–[R13] is inside
`FloodAlert_Report.pdf` / `.docx` (References section). The same sources
sit next to the data they support:

| Ref | Source | Used in |
|---|---|---|
| R9 | College requirement PDF `P15_Project_Requirements.pdf` (original, preserved unchanged in this folder) | Whole project brief, thresholds 15/30 cm, seed 42, D1–D5, rubric |
| R1 | Times of India, 7 Nov 2023 — experts study Lanka Corner, Avinashi Rd flyover, North Cbe flyover, Kikani, Kaleeswara Mill, ARC underpasses; Lanka Corner deaths | Phase 2 spots F01–F06 |
| R2 | Times of India, 24 Oct 2024 — pumps/drains at ARC, North Coimbatore, Lanka Corner, Avinashi Rd, Kikani | Phase 2 F01–F05 |
| R3 | The Hindu, 2 Nov 2023 — drowning at Lanka Corner underpass | Phase 2 F01 (risk 5) |
| R4 | The Hindu, 13 Oct 2024 — underpasses inundated; bus stuck at Sivanandha Colony; Peelamedu/Podanur flooding | Phase 2 F03, F11, F13 |
| R5 | The Hindu, 16 May 2024 — critical flooded locations incl. Shastri Rd, Sivananda Colony, Ukkadam flyover, Avinashi Rd subway | Phase 2 F02, F03, F07, F10 |
| R6 | New Indian Express, 19 May 2025 — ARC, Kanappa Nagar, Avinashi Rd underpasses submerged/shut; Singanallur worst-affected | Phase 2 F02, F03, F09, F12 |
| R7 | The Hindu, 10 Jun 2026 — monsoon pumps at Lanka Corner, Uppilipalayam, Kikani, Kaleeswara Mill | Phase 2 F01, F06, F08 |
| R8 | The Hindu, 18 Oct 2019 — GM Nagar Ukkadam inundation | Phase 2 F10 |
| R10 | Eclipse SUMO 1.29 documentation/tools — https://eclipse.dev/sumo | Phase 3 (executed here with pip `eclipse-sumo` 1.29.0) |
| R11 | kepler.gl — https://kepler.gl/demo | Phase 2 native export steps |
| R12 | Wokwi Arduino simulator — https://wokwi.com/arduino | Phase 1 import/run steps |
| R13 | OpenStreetMap / Overpass Turbo — https://overpass-turbo.eu (`tunnel=yes` query) | Phase 2 OSM layer (manual step) |

URLs for R1–R8 are recorded per-spot in `../Phase2_Kepler/flood_spots.csv`
(`source_url` column) and in `../Phase2_Kepler/data_sources.md`.

## AI-use declaration (summary)

AI assistance (Arena.ai agent mode) was used to draft/organise code and
documentation, run the Python Phase-1 logic test and headless SUMO 1.29
simulations in the sandbox, and generate charts/maps/reports from the
committed data files. The full declaration is in the report
(`FloodAlert_Report.pdf`, AI-Use Declaration section). Per course policy,
the student should verify everything, complete the Wokwi/kepler.gl browser
steps personally, and attach the prompt(s) used when submitting via
Google Classroom.

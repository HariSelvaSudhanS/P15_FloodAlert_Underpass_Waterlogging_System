# Final Report (D5) — FloodAlert P15

| File | What it is |
|---|---|
| `P15_Project_Requirements.pdf` | **Original college requirement PDF — preserved unchanged** (do not edit/replace) |
| `FloodAlert_Report.pdf` | Final report, **11 pages** (college range 10–15), ReportLab-generated from `build_report.py` |
| `FloodAlert_Report.docx` | Same content as editable Word document |
| `FloodAlert_Presentation.pptx` | 12-slide deck for the 5-minute demo/viva |
| `references.md` | Reference index (full list inside the report) |
| `build_report.py` | Rebuilds PDF/DOCX/PPTX from the committed Phase 1–4 data files |

Report structure: Title page · Abstract · 1 Problem & site · 2 Objectives
(CO/Bloom) · 3 Existing system · 4 Proposed system & architecture ·
5 Hardware & connections · 6 Phase 1 Wokwi · 7 Phase 2 kepler.gl ·
8 Phase 3 SUMO · 9 Phase 4 results/cost/recommendation ·
10 Advantages, limitations & honest status · 11 Conclusion & future work ·
12 Cost table · References · AI-Use Declaration.

Key executed numbers quoted in the report (all traceable to repo files):
Phase-1 logic test 5/5 PASS; Phase-2 13 spots (risk 5×3, 4×6, 3×3, 2×1);
SUMO A avg travel 42.87 s vs B 95.75 s (+52.88 s, +123.35%), completed
912 both; indicative field unit Rs 13,662.

**Before submitting**, complete the manual steps in report Section 10
(Wokwi link+screenshot, native kepler.gl export, SUMO-GUI screenshots,
site photos) and insert/replace figures accordingly — generated diagrams
are labelled and must not be passed off as tool screenshots.

Rebuild: `python3 build_report.py` (needs reportlab, python-docx, python-pptx).

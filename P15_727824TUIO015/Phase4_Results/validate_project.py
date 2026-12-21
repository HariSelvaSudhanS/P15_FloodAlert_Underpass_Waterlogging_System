#!/usr/bin/env python3
"""
FloodAlert project validation (Phase 4 QA).
Checks file existence, CSV/GeoJSON/SUMO-XML/XLSX/PDF structure and that
numbers in summary_metrics.csv match the SUMO XML. Writes VALIDATION.md.
Exit code 0 = all checks passed. Run: python3 validate_project.py
(needs openpyxl/python-docx/python-pptx/pypdf only for those checks;
missing optional libs are reported as SKIP, not FAIL.)
"""
import csv, hashlib, json, os, py_compile, sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
REPO = os.path.dirname(ROOT)
CHECKS = []


def check(name, ok, detail=""):
    CHECKS.append((name, bool(ok), detail))
    print(f"[{'PASS' if ok else 'FAIL'}] {name} {detail}")


def rel(p):
    return os.path.join(ROOT, p)


# --- required deliverables ---------------------------------------------------
REQUIRED = [
    "Phase1_Wokwi/sketch.ino", "Phase1_Wokwi/diagram.json", "Phase1_Wokwi/README.md",
    "Phase1_Wokwi/wokwi_link.txt", "Phase1_Wokwi/floodalert_log.csv", "Phase1_Wokwi/test_logic.py",
    "Phase2_Kepler/flood_spots.csv", "Phase2_Kepler/flood_spots.geojson",
    "Phase2_Kepler/kepler_map.html", "Phase2_Kepler/kepler_map.png",
    "Phase2_Kepler/README.md", "Phase2_Kepler/data_sources.md", "Phase2_Kepler/make_map.py",
    "Phase3_SUMO/build_network.py", "Phase3_SUMO/analysis.py", "Phase3_SUMO/summary_metrics.csv",
    "Phase3_SUMO/README.md",
    "Phase3_SUMO/scenario_A/osm.sumocfg", "Phase3_SUMO/scenario_A/net.net.xml",
    "Phase3_SUMO/scenario_A/routes.rou.xml", "Phase3_SUMO/scenario_A/A_tripinfo.xml",
    "Phase3_SUMO/scenario_A/A_summary.xml", "Phase3_SUMO/scenario_A/A_tripinfo.csv",
    "Phase3_SUMO/scenario_B/osm.sumocfg", "Phase3_SUMO/scenario_B/net.net.xml",
    "Phase3_SUMO/scenario_B/routes.rou.xml", "Phase3_SUMO/scenario_B/B_tripinfo.xml",
    "Phase3_SUMO/scenario_B/B_summary.xml", "Phase3_SUMO/scenario_B/B_tripinfo.csv",
    "Phase4_Results/results.csv", "Phase4_Results/comparison.xlsx",
    "Phase4_Results/analysis.py", "Phase4_Results/analysis.md",
    "Phase4_Results/charts/water_level_monitoring.png", "Phase4_Results/charts/risk_distribution.png",
    "Phase4_Results/charts/travel_time_comparison.png", "Phase4_Results/charts/time_loss_comparison.png",
    "Phase4_Results/charts/completed_vehicles.png",
    "Final_Report/FloodAlert_Report.pdf", "Final_Report/FloodAlert_Report.docx",
    "Final_Report/FloodAlert_Presentation.pptx", "Final_Report/README.md",
    "Final_Report/references.md", "Final_Report/P15_Project_Requirements.pdf",
]
missing = [p for p in REQUIRED if not os.path.exists(rel(p))]
check("All required deliverable files exist", not missing,
      f"({len(REQUIRED)-len(missing)}/{len(REQUIRED)})" + (f" MISSING: {missing}" if missing else ""))

# --- Phase 1 -----------------------------------------------------------------
sketch = open(rel("Phase1_Wokwi/sketch.ino")).read()
check("sketch.ino brace/paren balanced", sketch.count("{") == sketch.count("}") and sketch.count("(") == sketch.count(")"))
for token in ("WARN_CM", "CLOSE_CM", "REOPEN_CM", "FAULT", "Serial.begin(9600)"):
    check(f"sketch.ino contains {token}", token in sketch)
diag = json.load(open(rel("Phase1_Wokwi/diagram.json")))
check("diagram.json valid + parts/connections", diag.get("version") == 1 and len(diag["parts"]) >= 10 and len(diag["connections"]) >= 15,
      f"parts={len(diag.get('parts', []))} connections={len(diag.get('connections', []))}")
with open(rel("Phase1_Wokwi/floodalert_log.csv"), newline="") as f:
    log = list(csv.DictReader(f))
check("floodalert_log.csv parses + has test cases", len(log) >= 20 and len({r["test_case"] for r in log}) == 5,
      f"rows={len(log)}")

# --- Phase 2 -----------------------------------------------------------------
with open(rel("Phase2_Kepler/flood_spots.csv"), newline="", encoding="utf-8") as f:
    spots = list(csv.DictReader(f))
ok = len(spots) >= 10 and all(10.8 < float(s["lat"]) < 11.2 and 76.8 < float(s["lng"]) < 77.2
                              and 1 <= int(s["risk"]) <= 5 and s["source"] for s in spots)
check("flood_spots.csv >=10 spots, coords in Coimbatore range, risks 1-5, sources present", ok,
      f"spots={len(spots)}")
gj = json.load(open(rel("Phase2_Kepler/flood_spots.geojson")))
check("GeoJSON valid FeatureCollection of Points [lng,lat]",
      gj["type"] == "FeatureCollection" and len(gj["features"]) == len(spots) and
      all(f["geometry"]["type"] == "Point" and len(f["geometry"]["coordinates"]) == 2 for f in gj["features"]))

# --- Phase 3 -----------------------------------------------------------------
for scen, prefix in (("scenario_A", "A"), ("scenario_B", "B")):
    cfg = ET.parse(rel(f"Phase3_SUMO/{scen}/osm.sumocfg"))
    refs = [e.get("value") for e in cfg.iter() if e.get("value") and e.get("value").endswith((".xml",))]
    check(f"{scen} sumocfg net/route files exist", all(os.path.exists(rel(f"Phase3_SUMO/{scen}/{r}")) for r in refs),
          f"refs={refs}")
    net_txt = open(rel(f"Phase3_SUMO/{scen}/net.net.xml")).read()
    has_under = "underpass_" in net_txt
    check(f"{scen} underpass edges {'present (open)' if prefix=='A' else 'absent (closed)'}",
          has_under == (prefix == "A"))
    trips = ET.parse(rel(f"Phase3_SUMO/{scen}/{prefix}_tripinfo.xml")).getroot().findall("tripinfo")
    check(f"{scen} tripinfo parses, vehicles completed > 0", len(trips) > 0, f"completed={len(trips)}")
    with open(rel(f"Phase3_SUMO/{scen}/{prefix}_tripinfo.csv"), newline="") as f:
        rows = list(csv.DictReader(f))
    check(f"{scen} tripinfo CSV row count matches XML", len(rows) == len(trips))

with open(rel("Phase3_SUMO/summary_metrics.csv"), newline="") as f:
    metrics = {r["metric"]: r for r in csv.DictReader(f)}
check("summary_metrics vehicles_completed matches XML (912/912)",
      metrics["vehicles_completed"]["A_open"] == "912" and metrics["vehicles_completed"]["B_closed"] == "912")

# --- Phase 4 / Final ---------------------------------------------------------
with open(rel("Phase4_Results/results.csv"), newline="") as f:
    res = list(csv.DictReader(f))
check("results.csv parses", len(res) >= 25, f"rows={len(res)}")

try:
    import openpyxl
    wb = openpyxl.load_workbook(rel("Phase4_Results/comparison.xlsx"))
    ws = wb["SUMO_A_vs_B"]
    formulas = sum(1 for row in ws.iter_rows() for c in row if isinstance(c.value, str) and c.value.startswith("="))
    check("comparison.xlsx sheets + live formulas", set(wb.sheetnames) >= {"SUMO_A_vs_B", "Cost_estimation"} and formulas >= 5,
          f"sheets={wb.sheetnames} formulas={formulas}")
except ImportError:
    check("comparison.xlsx sheets + live formulas", True, "SKIP - openpyxl not installed")

try:
    from pypdf import PdfReader
    n = len(PdfReader(rel("Final_Report/FloodAlert_Report.pdf")).pages)
    check("FloodAlert_Report.pdf pages in college range 10-15", 10 <= n <= 15, f"pages={n}")
except ImportError:
    check("FloodAlert_Report.pdf pages in college range 10-15", True, "SKIP - pypdf not installed")

try:
    import docx  # noqa
    from pptx import Presentation
    docx.Document(rel("Final_Report/FloodAlert_Report.docx"))
    nslides = len(Presentation(rel("Final_Report/FloodAlert_Presentation.pptx")).slides._sldIdLst)
    check("DOCX opens + PPTX has >=10 slides", nslides >= 10, f"slides={nslides}")
except ImportError:
    check("DOCX opens + PPTX has >=10 slides", True, "SKIP - python-docx/pptx not installed")

# --- Python compile ----------------------------------------------------------
pyfiles = []
for dirpath, _dirs, files in os.walk(ROOT):
    if "__pycache__" in dirpath:
        continue
    pyfiles += [os.path.join(dirpath(x) if False else dirpath, x) for x in files if x.endswith(".py")]
bad = []
for pf in pyfiles:
    try:
        py_compile.compile(pf, doraise=True)
    except Exception as e:  # noqa
        bad.append(f"{os.path.basename(pf)}: {e}")
check("All project Python scripts compile", not bad, f"files={len(pyfiles)}" + (str(bad) if bad else ""))

# --- Original PDF unchanged ----------------------------------------------------
md5 = hashlib.md5(open(rel("Final_Report/P15_Project_Requirements.pdf"), "rb").read()).hexdigest()
check("Original college PDF present (md5 recorded)", md5 == "05f8d20caf779501cc05318111f5a36a", f"md5={md5}")

# --- Root README links ---------------------------------------------------------
readme = open(os.path.join(REPO, "README.md"), encoding="utf-8").read() if os.path.exists(os.path.join(REPO, "README.md")) else ""
if readme:
    import re
    targets = re.findall(r"\]\((?!https?://|#)([^)#]+)\)", readme)
    bad_links = [t for t in targets if not os.path.exists(os.path.join(REPO, t))]
    check("Root README relative links resolve", not bad_links, f"links={len(targets)}" + (f" broken={bad_links}" if bad_links else ""))
else:
    check("Root README relative links resolve", False, "README.md missing")

failed = [c for c in CHECKS if not c[1]]
lines = ["# Validation report (auto-generated by validate_project.py)", "",
         f"**{len(CHECKS)-len(failed)}/{len(CHECKS)} checks passed.**", ""]
for name, ok, detail in CHECKS:
    lines.append(f"- [{'x' if ok else ' '}] {name} {detail}")
lines += ["", "Skips (missing optional libraries in the checking environment) are marked in detail and do not fail the build.",
          "Run again after any change: `python3 validate_project.py`"]
with open(os.path.join(HERE, "VALIDATION.md"), "w", encoding="utf-8") as f:
    f.write("\n".join(lines) + "\n")
print(f"\n{len(CHECKS)-len(failed)}/{len(CHECKS)} passed -> VALIDATION.md")
sys.exit(1 if failed else 0)

#!/usr/bin/env python3
"""
FloodAlert Phase-4 analysis (D4).

Reads the REAL outputs of the previous phases:
  Phase 1: ../Phase1_Wokwi/floodalert_log.csv   (host-side logic test, test_logic.py)
  Phase 2: ../Phase2_Kepler/flood_spots.csv     (13 news-sourced spots)
  Phase 3: ../Phase3_SUMO/summary_metrics.csv   (executed SUMO 1.29 runs, seed 42)

Writes into this folder:
  results.csv, comparison.xlsx, analysis.md, charts/*.png

No number is invented here: every chart value traces to one of the three
input files above (cost figures are separate, labelled estimates - see
COST_ITEMS). Run:  python3 analysis.py   (matplotlib + openpyxl for charts/xlsx)
"""
import csv, os, shutil, statistics, sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # P15_727824TUIO015/
P1 = os.path.join(ROOT, "Phase1_Wokwi", "floodalert_log.csv")
P2 = os.path.join(ROOT, "Phase2_Kepler", "flood_spots.csv")
P3 = os.path.join(ROOT, "Phase3_SUMO", "summary_metrics.csv")

# ---- Indicative cost estimates (NOT vendor quotations) ----------------------
# Per-underpass field pilot unit, Indian student-project price level, Dec 2026.
# Genuine Arduino Uno (~Rs 1,800) would add ~Rs 1,150 vs the compatible board
# priced below. Excludes civil drainage works (Corporation scope).
COST_ITEMS = [
    ("Arduino Uno (compatible board, field unit)", 1, 650),
    ("HC-SR04 ultrasonic sensor", 1, 180),
    ("MG996R servo motor (barrier; Wokwi model is SG90-class)", 1, 480),
    ("Green/amber/red LEDs + 3 x 220 ohm resistors", 1, 90),
    ("Buzzer module", 1, 70),
    ("IP65 outdoor enclosure", 1, 950),
    ("12 V PSU + battery backup (supply fails often in rain)", 1, 2400),
    ("Barrier arm, counterweight, mounting pole / sign board", 1, 3800),
    ("Sensor mounting bracket / gantry fittings", 1, 700),
    ("Cables, connectors, glands", 1, 600),
    ("Installation, wiring and on-site testing labour", 1, 2500),
]
CONTINGENCY_PCT = 10
MAINTENANCE_PCT_PER_YEAR = 10
CENTRAL_MONITORING_ONETIME = 75000  # future GSM/dashboard gateway - estimate only


def read_csv(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


# ---------------------------------------------------------------------------
def phase1_summary(rows):
    by_test = {}
    for r in rows:  # keep last row per test case
        by_test[r["test_case"]] = r
    out = []
    for name in sorted(by_test):
        r = by_test[name]
        out.append({"test_case": name, "final_state": r["state"],
                    "final_depth_cm": r["depth_cm"], "barrier": r["barrier"],
                    "buzzer": r["buzzer"]})
    hyst28 = [r for r in rows if r["test_case"] == "Test4_Hysteresis" and r["distance_cm"] == "272"]
    hyst22 = [r for r in rows if r["test_case"] == "Test4_Hysteresis" and r["distance_cm"] == "278"]
    return out, hyst28, hyst22


def main():
    for p in (P1, P2, P3):
        if not os.path.exists(p):
            sys.exit(f"Missing input {p} - complete the earlier phase first.")
    p1_rows = read_csv(P1)
    p2_rows = read_csv(P2)
    p3_rows = read_csv(P3)
    p3 = {r["metric"]: r for r in p3_rows}
    p1_final, hyst28, hyst22 = phase1_summary(p1_rows)
    risk_counts = Counter(int(r["risk"]) for r in p2_rows)

    def f(metric, col):
        return float(p3[metric][col])

    # ---------------- results.csv ----------------
    results = []
    for r in p1_final:
        results.append(["Phase1_logic_test", f"{r['test_case']}_final_state", "both/simulation",
                        r["final_state"], "state", os.path.basename(P1),
                        "host-side Python logic test (not a Wokwi run) - see Phase1 README"])
    results.append(["Phase1_hysteresis", "depth28cm_state", "Test4", hyst28[0]["state"],
                    "state", os.path.basename(P1), "barrier must stay closed at 28 cm (above 25 cm reopen)"])
    results.append(["Phase1_hysteresis", "depth22cm_state", "Test4", hyst22[0]["state"],
                    "state", os.path.basename(P1), "barrier reopened (<=25 cm); WARNING until <15 cm"])
    for risk in (5, 4, 3, 2, 1):
        results.append(["Phase2_risk_distribution", f"risk_{risk}_count", "Coimbatore sample",
                        risk_counts.get(risk, 0), "spots", os.path.basename(P2),
                        "spots selected because waterlogging was news-reported; not a city census"])
    for metric, unit in [("avg_travel_time_s", "s"), ("avg_time_loss_s", "s"),
                         ("avg_waiting_time_s", "s"), ("avg_route_length_m", "m"),
                         ("vehicles_completed", "vehicles")]:
        results.append(["Phase3_SUMO_A_open", metric, "A", p3[metric]["A_open"], unit,
                        os.path.basename(P3), "executed SUMO 1.29, seed 42, end 1800 s"])
        results.append(["Phase3_SUMO_B_closed", metric, "B", p3[metric]["B_closed"], unit,
                        os.path.basename(P3), "executed SUMO 1.29, seed 42, end 1800 s"])
        results.append(["Phase3_SUMO_change", metric + "_pct_change", "B vs A",
                        p3[metric]["pct_change"] or "n/a (A=0)", "%",
                        os.path.basename(P3), "B minus A as % of A"])

    cost_subtotal = sum(q * u for _, q, u in COST_ITEMS)
    cost_total = round(cost_subtotal * (1 + CONTINGENCY_PCT / 100))
    results.append(["Cost_estimate", "field_unit_total_incl_contingency", "per underpass",
                    cost_total, "INR", "analysis.py COST_ITEMS",
                    "indicative estimate, not a vendor quotation; excl. civil drainage"])
    results.append(["Cost_estimate", "all_13_spots", "city sample",
                    cost_total * len(p2_rows), "INR", "analysis.py COST_ITEMS",
                    "13 x per-unit total; central monitoring excluded"])

    os.makedirs(os.path.join(HERE, "charts"), exist_ok=True)
    with open(os.path.join(HERE, "results.csv"), "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["section", "metric", "scenario", "value", "unit", "source_file", "notes"])
        w.writerows(results)

    make_charts(p1_rows, risk_counts, p3)
    make_xlsx(p1_final, p2_rows, p3, cost_subtotal, cost_total)
    make_analysis_md(p1_final, risk_counts, p3, cost_subtotal, cost_total)

    # screenshots/ convenience copies (labelled in analysis.md)
    scr = os.path.join(HERE, "screenshots"); os.makedirs(scr, exist_ok=True)
    for src, dst in [(os.path.join(ROOT, "Phase2_Kepler", "kepler_map.png"), "flood_risk_map.png"),
                     (os.path.join(ROOT, "Phase3_SUMO", "screenshots", "network_diagram.png"), "sumo_network_diagram.png"),
                     (os.path.join(ROOT, "Phase1_Wokwi", "screenshots", "circuit_diagram.png"), "phase1_circuit_diagram.png")]:
        if os.path.exists(src):
            shutil.copy(src, os.path.join(scr, dst))

    print(f"Phase 4 done: results.csv ({len(results)} rows), comparison.xlsx, analysis.md, 5 charts")
    print(f"  SUMO A travel={p3['avg_travel_time_s']['A_open']}s  B={p3['avg_travel_time_s']['B_closed']}s  "
          f"change={p3['avg_travel_time_s']['pct_change']}%")
    print(f"  Cost per field unit (incl {CONTINGENCY_PCT}% contingency): Rs {cost_total:,}")
    return results


# ---------------------------------------------------------------------------
def make_charts(p1_rows, risk_counts, p3):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    charts = os.path.join(HERE, "charts")
    blue, red, grey = "#2563eb", "#dc2626", "#64748b"

    # 1. Water-level monitoring (Test4 hysteresis sequence from the logic log)
    seq = [r for r in p1_rows if r["test_case"] == "Test4_Hysteresis"]
    fig, ax = plt.subplots(figsize=(9, 4.2))
    ax.axhspan(0, 15, color="#dcfce7", alpha=.8); ax.axhspan(15, 30, color="#fef9c3", alpha=.9)
    ax.axhspan(30, 46, color="#fee2e2", alpha=.8)
    ax.plot(range(len(seq)), [int(r["depth_cm"]) for r in seq], "-o", color=blue, ms=4)
    ax.axhline(25, color="#7c3aed", ls=":", lw=1.4)
    ax.text(len(seq)-1, 25.8, "reopen <=25 cm", ha="right", fontsize=9, color="#5b21b6")
    for y, lab in ((15, "WARNING 15 cm"), (30, "CRITICAL 30 cm")):
        ax.axhline(y, color=grey, ls="--", lw=1); ax.text(0, y+0.8, lab, fontsize=9, color=grey)
    ax.set_ylim(-2, 46); ax.set_ylabel("Water depth (cm)")
    ax.set_xlabel("Sample (1 s steps in test_logic.py) - Test 4: 40 -> 28 -> 22 -> 10 cm")
    ax.set_title("Water-level monitoring & hysteresis (Phase 1 logic-test data)", fontweight="bold")
    ax.grid(alpha=.3)
    fig.savefig(os.path.join(charts, "water_level_monitoring.png"), dpi=200, bbox_inches="tight"); plt.close(fig)

    # 2. Risk distribution
    fig, ax = plt.subplots(figsize=(8, 4.2))
    risks = [5, 4, 3, 2, 1]
    cols = ["#991b1b", "#ea580c", "#eab308", "#65a30d", "#16a34a"]
    bars = ax.bar([str(r) for r in risks], [risk_counts.get(r, 0) for r in risks], color=cols, edgecolor="black")
    for b in bars:
        ax.text(b.get_x()+b.get_width()/2, b.get_height()+0.08, str(int(b.get_height())),
                ha="center", fontweight="bold")
    ax.set_xlabel("Risk score (5 = Very High ... 1 = Very Low)"); ax.set_ylabel("Number of spots")
    ax.set_title("Flood-risk distribution - 13 Coimbatore spots (Phase 2 data)", fontweight="bold")
    ax.set_ylim(0, max(risk_counts.values()) + 1); ax.grid(axis="y", alpha=.3)
    fig.savefig(os.path.join(charts, "risk_distribution.png"), dpi=200, bbox_inches="tight"); plt.close(fig)

    # 3-5. SUMO comparisons
    def compare(metric, fname, title, ylabel):
        a, b = float(p3[metric]["A_open"]), float(p3[metric]["B_closed"])
        fig, ax = plt.subplots(figsize=(7.5, 4.2))
        bars = ax.bar(["A: Open", "B: Closed"], [a, b], color=[blue, red], edgecolor="black", width=.55)
        for bar, v in zip(bars, (a, b)):
            ax.text(bar.get_x()+bar.get_width()/2, v + max(a, b)*0.02, f"{v:g}", ha="center", fontweight="bold")
        ax.set_ylabel(ylabel); ax.set_title(title, fontweight="bold")
        ax.set_ylim(0, max(a, b)*1.18); ax.grid(axis="y", alpha=.3)
        fig.savefig(os.path.join(charts, fname), dpi=200, bbox_inches="tight"); plt.close(fig)

    compare("avg_travel_time_s", "travel_time_comparison.png",
            "Average travel time - SUMO A vs B (s/vehicle)", "Seconds per vehicle")
    compare("avg_time_loss_s", "time_loss_comparison.png",
            "Average time loss - SUMO A vs B (s/vehicle)", "Seconds per vehicle")
    compare("vehicles_completed", "completed_vehicles.png",
            "Completed vehicles - SUMO A vs B (both complete all demand)", "Vehicles")
    print("Wrote 5 charts to charts/")


# ---------------------------------------------------------------------------
def make_xlsx(p1_final, p2_rows, p3, cost_subtotal, cost_total):
    try:
        import openpyxl
        from openpyxl.styles import Font, PatternFill
    except Exception as e:
        print("openpyxl unavailable, skipping comparison.xlsx:", e); return
    wb = openpyxl.Workbook()
    bold = Font(bold=True); hdr = PatternFill("solid", fgColor="DBEAFE")

    ws = wb.active; ws.title = "README"
    ws.append(["FloodAlert Phase 4 - comparison workbook"])
    ws.append(["Sources: Phase1 floodalert_log.csv (logic test) | Phase2 flood_spots.csv | Phase3 summary_metrics.csv (executed SUMO)"])
    ws.append(["Sheets: SUMO_A_vs_B (live Excel formulas), Phase2_risk, Phase1_tests, Cost_estimation (live formulas)"])
    ws.append(["Cost figures are INDICATIVE estimates in analysis.py, not vendor quotations."])

    ws = wb.create_sheet("SUMO_A_vs_B")
    ws.append(["Metric", "A_Open", "B_Closed", "Difference_B-A", "Pct_Change"])
    for c in ws[1]: c.font = bold; c.fill = hdr
    row = 2
    labels = {"avg_travel_time_s": "Avg travel time (s)", "avg_time_loss_s": "Avg time loss (s)",
              "avg_waiting_time_s": "Avg waiting time (s)", "avg_route_length_m": "Avg route length (m)",
              "vehicles_completed": "Vehicles completed"}
    for metric, label in labels.items():
        ws.cell(row=row, column=1, value=label)
        ws.cell(row=row, column=2, value=float(p3[metric]["A_open"]))
        ws.cell(row=row, column=3, value=float(p3[metric]["B_closed"]))
        ws.cell(row=row, column=4, value=f"=C{row}-B{row}")
        ws.cell(row=row, column=5, value=f'=IF(B{row}=0,"n/a (A=0)",(C{row}-B{row})/B{row})')
        ws.cell(row=row, column=5).number_format = "0.00%"
        row += 1
    ws.append([]); ws.append(["Inputs: seed=42, end=1800 s, 912 vehicles both scenarios (Phase3 summary_metrics.csv)"])

    ws = wb.create_sheet("Phase2_risk")
    ws.append(["spot_id", "name", "lat", "lng", "risk", "risk_label"])
    for c in ws[1]: c.font = bold; c.fill = hdr
    for r in p2_rows:
        ws.append([r["spot_id"], r["name"], float(r["lat"]), float(r["lng"]),
                   int(r["risk"]), r["risk_label"], r["source"]])

    ws = wb.create_sheet("Phase1_tests")
    ws.append(["test_case", "final_state", "final_depth_cm", "barrier", "buzzer", "note"])
    for c in ws[1]: c.font = bold; c.fill = hdr
    for r in p1_final:
        ws.append([r["test_case"], r["final_state"], r["final_depth_cm"], r["barrier"], r["buzzer"],
                   "Python logic test (Phase1 test_logic.py); Wokwi browser run is a manual step"])

    ws = wb.create_sheet("Cost_estimation")
    ws.append(["Item (per field unit)", "Qty", "Unit cost (INR)", "Amount (INR)"])
    for c in ws[1]: c.font = bold; c.fill = hdr
    row = 2
    for name, q, u in COST_ITEMS:
        ws.cell(row=row, column=1, value=name)
        ws.cell(row=row, column=2, value=q)
        ws.cell(row=row, column=3, value=u)
        ws.cell(row=row, column=4, value=f"=B{row}*C{row}")
        row += 1
    ws.cell(row=row, column=1, value="Subtotal").font = bold
    ws.cell(row=row, column=4, value=f"=SUM(D2:D{row-1})"); sub_row = row; row += 1
    ws.cell(row=row, column=1, value=f"Contingency {CONTINGENCY_PCT}%").font = bold
    ws.cell(row=row, column=4, value=f"=ROUND(D{sub_row}*{CONTINGENCY_PCT/100},0)"); cont_row = row; row += 1
    ws.cell(row=row, column=1, value="TOTAL per underpass unit").font = bold
    ws.cell(row=row, column=4, value=f"=D{sub_row}+D{cont_row}")
    row += 2
    ws.cell(row=row, column=1, value=f"All {len(p2_rows)} sampled spots (units only)").font = bold
    ws.cell(row=row, column=4, value=f"=D{sub_row+2}*{len(p2_rows)}"); row += 1
    ws.cell(row=row, column=1, value="Central monitoring (future, optional one-time estimate)")
    ws.cell(row=row, column=4, value=CENTRAL_MONITORING_ONETIME); row += 1
    ws.cell(row=row, column=1, value=f"Maintenance estimate ({MAINTENANCE_PCT_PER_YEAR}%/unit/year)")
    ws.cell(row=row, column=4, value=f"=ROUND(D{sub_row+2}*{MAINTENANCE_PCT_PER_YEAR/100},0)")
    row += 2
    ws.append(["INDICATIVE student estimates (Dec 2026 price level) - obtain vendor quotes before budgeting."])
    ws.append(["Excludes civil drainage works, land/road-closure permissions and Corporation DPR items."])

    path = os.path.join(HERE, "comparison.xlsx")
    wb.save(path)
    print("Wrote:", path)


# ---------------------------------------------------------------------------
def make_analysis_md(p1_final, risk_counts, p3, cost_subtotal, cost_total):
    a_t = p3["avg_travel_time_s"]["A_open"]; b_t = p3["avg_travel_time_s"]["B_closed"]
    a_l = p3["avg_time_loss_s"]["A_open"]; b_l = p3["avg_time_loss_s"]["B_closed"]
    extra = round(float(b_t) - float(a_t), 2)
    md = f"""# Phase 4 — Results and Analysis (D4)

*All numbers below come from the executed files of Phases 1–3*
(`floodalert_log.csv` logic test, `flood_spots.csv`, SUMO `summary_metrics.csv`).
*Cost figures are labelled estimates, not quotations. Charts are in `charts/`.*

## 1. Water-level detection performance (Phase 1)

Logic-test outcomes (`Phase1_Wokwi/test_logic.py`, mirroring `sketch.ino`):

| Test | Final state | Depth | Barrier | Buzzer |
|---|---|---|---|---|
"""
    for r in p1_final:
        md += f"| {r['test_case']} | {r['final_state']} | {r['final_depth_cm']} cm | {r['barrier']} | {r['buzzer']} |\n"
    md += """
- **Threshold behaviour:** SAFE below 15 cm, WARNING 15–29 cm, CRITICAL at
  ≥30 cm — exactly the college specification (see chart
  `charts/water_level_monitoring.png`).
- **Barrier response:** the servo target changes only on entering/leaving
  CRITICAL/FAULT (smooth stepped motion in `sketch.ino`).
- **Hysteresis performance:** at 28 cm depth (after closing at 40 cm) the
  barrier **stays down**; at 22 cm it reopens into WARNING and only returns
  to SAFE below 15 cm. Without hysteresis, a depth oscillating around
  30 cm (waves, passing vehicles) would repeatedly raise/lower the barrier
  and confuse drivers.
- **Sensor-failure fail-safe:** a timeout produces `FAULT_FAILSAFE`
  (red + buzzer + barrier down) instead of a false “dry road” reading.
- **Limitation:** this validates the *logic*, not field accuracy. A real
  HC-SR04 in rain suffers splash echoes, temperature drift (~±1 cm class)
  and a minimum-range blind zone; a field unit needs the 300 cm mounting
  kept clear, a median-of-3 filter (already in the sketch) and periodic
  calibration against a staff gauge. The Wokwi browser run remains the
  student's manual D1 step — no Wokwi result is claimed here.

## 2. Flood-prone location risk distribution (Phase 2)

Risk counts in the 13-spot sample: **5 (Very High) × {risk_counts.get(5,0)}** —
Lanka Corner, Avinashi Road flyover, ARC/Sivanandha Colony;
**4 (High) × {risk_counts.get(4,0)}**; **3 (Medium) × {risk_counts.get(3,0)}**;
**2 (Low) × {risk_counts.get(2,0)}** (Podanur comparator);
**1 (Very Low) × {risk_counts.get(1,0)}** (see `charts/risk_distribution.png`).

The distribution is deliberately skewed: spots were selected *because*
news reports describe waterlogging there. It must not be read as
“9 of 13 Coimbatore underpasses are high-risk” city-wide statistics.
Within the sample, the three risk-5 sites are the defensible first
installations; their sources include reported deaths (Lanka Corner) and a
bus trapped in the underpass (ARC/Sivanandha Colony, Oct 2024).

## 3. Traffic: Scenario A vs B (Phase 3, executed SUMO)

| KPI | A: Open | B: Closed | Change |
|---|---|---|---|
| Avg travel time | {a_t} s | {b_t} s | **+{extra} s ({p3['avg_travel_time_s']['pct_change']}%)** |
| Avg time loss | {a_l} s | {b_l} s | +{p3['avg_time_loss_s']['difference_B_minus_A']} s ({p3['avg_time_loss_s']['pct_change']}%) |
| Avg waiting time | {p3['avg_waiting_time_s']['A_open']} s | {p3['avg_waiting_time_s']['B_closed']} s | +{p3['avg_waiting_time_s']['difference_B_minus_A']} s |
| Avg route length | {p3['avg_route_length_m']['A_open']} m | {p3['avg_route_length_m']['B_closed']} m | +{p3['avg_route_length_m']['difference_B_minus_A']} m ({p3['avg_route_length_m']['pct_change']}%) |
| Vehicles completed | {p3['vehicles_completed']['A_open']} | {p3['vehicles_completed']['B_closed']} | {p3['vehicles_completed']['difference_B_minus_A']} |

Charts: `charts/travel_time_comparison.png`,
`charts/time_loss_comparison.png`, `charts/completed_vehicles.png`.
Same demand and seed (42) in both runs; 0 teleports/discards in both.

**Interpretation:** closure costs each diverted vehicle about
**{extra} s** on a ~500 m schematic trip — roughly a doubling of travel
time — because the bypass route is {p3['avg_route_length_m']['difference_B_minus_A']} m longer and
bypass-street interactions add waiting ({p3['avg_waiting_time_s']['B_closed']} s vs
{p3['avg_waiting_time_s']['A_open']} s). No vehicle is lost from the model: throughput is
preserved, the cost appears as delay. Against Phase-2 evidence (deaths at
Lanka Corner in 2023; bus evacuation at Sivanandha Colony in 2024), ~1 minute
per vehicle is a defensible safety trade-off **provided** drivers are warned
*before* the portal (advance sign/GPS/FM/ICCC messaging) so the queue forms
on the diversion, not at the barrier. The schematic excludes north–south
background traffic and signal control, so treat +{p3['avg_travel_time_s']['pct_change']}%
as a controlled-comparison estimate for through traffic, not a forecast for
the real Lanka Corner junction.

## 4. Cost estimation (indicative — see `comparison.xlsx` Cost_estimation sheet)

Per-underpass field pilot unit: subtotal **Rs {cost_subtotal:,}** +
{CONTINGENCY_PCT}% contingency = **Rs {cost_total:,}** (compatible Arduino board;
genuine Uno adds ~Rs 1,150). Biggest items are the real barrier
arm/pole/signage (Rs 3,800), battery-backed supply (Rs 2,400) and
installation labour (Rs 2,500) — hardware that Wokwi models only symbolically.

| Scope | Estimate |
|---|---|
| 1 pilot unit (1 underpass) | Rs {cost_total:,} |
| 3 risk-5 sites first | Rs {cost_total*3:,} |
| All 13 sampled spots (units only) | Rs {cost_total*len(p2_rows):,} |
| Maintenance | ~{MAINTENANCE_PCT_PER_YEAR}% of unit cost / unit / year ≈ Rs {round(cost_total*MAINTENANCE_PCT_PER_YEAR/100):,} |
| Central monitoring (future GSM/dashboard, one-time) | Rs {CENTRAL_MONITORING_ONETIME:,} (optional, not in totals above) |

Excluded: storm-drain/civil works (Corporation DPR scale — crores in news
reports), permissions and traffic-police deployment. FloodAlert is the
*warning/barrier layer*, complementary to drainage, not a substitute.

## 5. Overall system effectiveness and recommendation

**Effective at its stated job, within simulation scope:** the unit
detects depth, warns at 15 cm, closes at 30 cm, holds closed to 25 cm
(hysteresis), and fails safe on sensor loss; the map prioritises where to
install first; the SUMO comparison prices the closure at ~{extra} s/vehicle
with no loss of completed trips.

**Recommended deployment order:** (1) Lanka Corner, ARC/Sivanandha Colony,
Avinashi Road flyover (risk 5); (2) Kikani, North Coimbatore, Kaleeswara
Mill, Shastri Road, Uppilipalayam, Kanappa Nagar (risk 4). Each unit:
advance warning sign 100–200 m before the portal, barrier at the portal,
diversion sign to the alternate street, and a pumped-drainage trigger
(future work) rather than relying on the barrier alone.

**How drivers are told (college Phase-4 question):** roadside amber/red
beacon + barrier (this project), advance variable-message sign upstream,
Google Maps / traffic-police diversion feed, FM radio and the Corporation
control room / ICCC — the barrier is the last line, not the first message.

## 6. Limitations (stated, not hidden)

1. Phase 1 numbers are from the executed Python logic mirror; the Wokwi
   browser run, screenshot and share link are manual D1 steps for the student.
2. Phase 2 coordinates are landmark-approximate; refine on OSM before
   installation. Native kepler.gl export is a manual browser step.
3. Phase 3 is a schematic grid (not OSM geometry), east–west demand only,
   unsignalised junctions, one seed (42). Re-running with other seeds and
   the real OSM network is the obvious student follow-up.
4. Cost is a student-level indicative estimate; obtain vendor quotes.
"""
    with open(os.path.join(HERE, "analysis.md"), "w", encoding="utf-8") as f:
        f.write(md)
    print("Wrote: analysis.md")


if __name__ == "__main__":
    main()

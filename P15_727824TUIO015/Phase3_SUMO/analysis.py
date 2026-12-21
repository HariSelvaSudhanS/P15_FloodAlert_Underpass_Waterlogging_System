#!/usr/bin/env python3
"""
FloodAlert Phase-3 analysis: parse SUMO tripinfo/summary XML, convert to
CSV, and compare Scenario A (underpass open) vs B (underpass closed).

Identical inputs for both runs (see build_network.py):
  seed = 42, simulation end = 1800 s, same demand (912 vehicles:
  840 cars + 72 buses, east-west through traffic), same network except
  the two underpass edges removed in Scenario B.

Outputs (next to this file / in scenario folders):
  scenario_A/A_tripinfo.csv, scenario_B/B_tripinfo.csv   (XML -> CSV)
  summary_metrics.csv                                    (A vs B KPIs)

Standard library only. Run AFTER build_network.py has run both scenarios:
  python3 analysis.py
"""
import csv, os, statistics, sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))


def analyse(prefix, folder):
    trip_path = os.path.join(folder, f"{prefix}_tripinfo.xml")
    smry_path = os.path.join(folder, f"{prefix}_summary.xml")
    if not (os.path.exists(trip_path) and os.path.exists(smry_path)):
        sys.exit(f"Missing SUMO outputs in {folder} - run build_network.py first.")

    trips = ET.parse(trip_path).getroot().findall("tripinfo")
    if not trips:
        sys.exit(f"No completed trips in {trip_path}")

    # XML -> CSV conversion (same fields a student gets from xml2csv.py)
    csv_path = os.path.join(folder, f"{prefix}_tripinfo.csv")
    fields = ["id", "vType", "depart", "arrival", "duration", "routeLength",
              "waitingTime", "timeLoss", "departDelay"]
    with open(csv_path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        for t in trips:
            w.writerow({k: t.get(k, "") for k in fields})

    def vals(key):
        return [float(t.get(key)) for t in trips if t.get(key) not in (None, "")]

    steps = ET.parse(smry_path).getroot().findall("step")
    last = steps[-1].attrib if steps else {}

    return {
        "scenario": f"{prefix} ({'open' if prefix == 'A' else 'closed/diversion'})",
        "vehicles_completed": len(trips),
        "avg_travel_time_s": round(statistics.mean(vals("duration")), 2),
        "avg_time_loss_s": round(statistics.mean(vals("timeLoss")), 2),
        "avg_waiting_time_s": round(statistics.mean(vals("waitingTime")), 2),
        "avg_route_length_m": round(statistics.mean(vals("routeLength")), 1),
        "summary_inserted": last.get("inserted", ""),
        "summary_teleports": last.get("teleports", ""),
        "summary_discarded": last.get("discarded", ""),
        "mean_waiting_time_summary_s": last.get("meanWaitingTime", ""),
        "_csv": csv_path,
    }


def pct_change(new, old):
    return round((new - old) / old * 100, 2) if old else ""


def main():
    a = analyse("A", os.path.join(HERE, "scenario_A"))
    b = analyse("B", os.path.join(HERE, "scenario_B"))

    extra_delay = round(b["avg_travel_time_s"] - a["avg_travel_time_s"], 2)
    rows = [
        {"metric": "avg_travel_time_s", "A_open": a["avg_travel_time_s"],
         "B_closed": b["avg_travel_time_s"], "difference_B_minus_A": extra_delay,
         "pct_change": pct_change(b["avg_travel_time_s"], a["avg_travel_time_s"])},
        {"metric": "avg_time_loss_s", "A_open": a["avg_time_loss_s"],
         "B_closed": b["avg_time_loss_s"],
         "difference_B_minus_A": round(b["avg_time_loss_s"] - a["avg_time_loss_s"], 2),
         "pct_change": pct_change(b["avg_time_loss_s"], a["avg_time_loss_s"])},
        {"metric": "avg_waiting_time_s", "A_open": a["avg_waiting_time_s"],
         "B_closed": b["avg_waiting_time_s"],
         "difference_B_minus_A": round(b["avg_waiting_time_s"] - a["avg_waiting_time_s"], 2),
         "pct_change": pct_change(b["avg_waiting_time_s"], a["avg_waiting_time_s"])},
        {"metric": "avg_route_length_m", "A_open": a["avg_route_length_m"],
         "B_closed": b["avg_route_length_m"],
         "difference_B_minus_A": round(b["avg_route_length_m"] - a["avg_route_length_m"], 1),
         "pct_change": pct_change(b["avg_route_length_m"], a["avg_route_length_m"])},
        {"metric": "vehicles_completed", "A_open": a["vehicles_completed"],
         "B_closed": b["vehicles_completed"],
         "difference_B_minus_A": b["vehicles_completed"] - a["vehicles_completed"],
         "pct_change": pct_change(b["vehicles_completed"], a["vehicles_completed"])},
    ]

    out = os.path.join(HERE, "summary_metrics.csv")
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader(); w.writerows(rows)

    print(f"Scenario A (open):   completed={a['vehicles_completed']} "
          f"avgTravel={a['avg_travel_time_s']}s avgTimeLoss={a['avg_time_loss_s']}s "
          f"inserted={a['summary_inserted']} teleports={a['summary_teleports']}")
    print(f"Scenario B (closed): completed={b['vehicles_completed']} "
          f"avgTravel={b['avg_travel_time_s']}s avgTimeLoss={b['avg_time_loss_s']}s "
          f"inserted={b['summary_inserted']} teleports={b['summary_teleports']}")
    print(f"Additional delay per vehicle when diverted: {extra_delay} s "
          f"({pct_change(b['avg_travel_time_s'], a['avg_travel_time_s'])}%)")
    print("Wrote:", a["_csv"]); print("Wrote:", b["_csv"]); print("Wrote:", out)
    return a, b, rows


def make_network_diagram():
    """Schematic diagram of the SUMO grid (generated figure, not a SUMO-GUI screenshot)."""
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except Exception as e:
        print("matplotlib unavailable, skipping network diagram:", e); return
    sys.path.insert(0, HERE)
    from build_network import NODES, EDGES
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5.2), sharex=True, sharey=True)
    for ax, title, under in ((ax1, "Scenario A - underpass OPEN", True),
                             (ax2, "Scenario B - underpass CLOSED (diversion)", False)):
        for a, b, kind in EDGES:
            if kind == "underpass" and not under:
                x1, y1 = NODES[a]; x2, y2 = NODES[b]
                ax.plot([x1, x2], [y1, y2], color="#ef4444", lw=3, ls=(0, (2, 2)), zorder=2)
                continue
            x1, y1 = NODES[a]; x2, y2 = NODES[b]
            col = "#dc2626" if kind == "underpass" else "#2563eb"
            lw = 4 if kind == "underpass" else 2
            ax.plot([x1, x2], [y1, y2], color=col, lw=lw, zorder=2)
            pass
        ax.text(0, 22, "UNDERPASS" if under else "CLOSED", color="#b91c1c",
                ha="center", fontsize=9, fontweight="bold",
                bbox=dict(fc="white", alpha=.85, ec="none", pad=1.5))
        for nid, (x, y) in NODES.items():
            ax.scatter([x], [y], s=45, c="white", edgecolors="black", zorder=3)
            ax.text(x, y + 11, nid, ha="center", fontsize=7)
        ax.set_title(title, fontsize=11, fontweight="bold")
        ax.set_aspect("equal"); ax.grid(alpha=.3)
        ax.set_xlabel("x (m, schematic)"); ax.set_ylabel("y (m, schematic)")
    fig.suptitle("FloodAlert Phase 3 - schematic Lanka Corner grid (~500 m x 500 m)\n"
                 "Red = underpass edges WP-C-EP. Generated diagram, not a SUMO-GUI screenshot.",
                 fontsize=11, fontweight="bold", y=1.02)
    outd = os.path.join(HERE, "screenshots"); os.makedirs(outd, exist_ok=True)
    path = os.path.join(outd, "network_diagram.png")
    fig.savefig(path, dpi=200, bbox_inches="tight"); plt.close(fig)
    print("Wrote:", path)


if __name__ == "__main__":
    main()
    make_network_diagram()

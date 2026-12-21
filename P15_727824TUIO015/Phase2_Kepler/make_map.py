#!/usr/bin/env python3
"""
Regenerate Phase-2 map artefacts from flood_spots.csv:
  - flood_spots.geojson   (valid GeoJSON Point features, kepler.gl-ready)
  - kepler_map.png        (offline PNG risk map, matplotlib)
  - kepler_map.html       (self-contained offline interactive map)

Honesty note: kepler_map.png/.html here are generated offline from the same
CSV/GeoJSON data. A native kepler.gl PNG/HTML export requires a browser
session at kepler.gl/demo - exact steps are in README.md. The data plotted
is identical either way, so no location or risk value is invented by the
export step.

Run:  python3 make_map.py    (PNG needs matplotlib; GeoJSON/HTML need stdlib only)
"""
import csv, html, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
CSV = os.path.join(HERE, "flood_spots.csv")
RISK_COLORS = {5: "#991b1b", 4: "#ea580c", 3: "#eab308", 2: "#65a30d", 1: "#16a34a"}
RISK_LABELS = {5: "5 Very High", 4: "4 High", 3: "3 Medium", 2: "2 Low", 1: "1 Very Low"}


def load_rows():
    with open(CSV, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        r["lat"] = float(r["lat"]); r["lng"] = float(r["lng"]); r["risk"] = int(r["risk"])
    return rows


def write_geojson(rows):
    feats = []
    for r in rows:
        feats.append({
            "type": "Feature",
            "geometry": {"type": "Point", "coordinates": [r["lng"], r["lat"]]},
            "properties": {k: r[k] for k in
                           ["spot_id", "name", "risk", "risk_label", "reason", "type",
                            "source", "verification"]},
        })
    fc = {"type": "FeatureCollection", "features": feats}
    path = os.path.join(HERE, "flood_spots.geojson")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(fc, f, indent=2, ensure_ascii=False)
    return path


def write_png(rows):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D

    fig, ax = plt.subplots(figsize=(12, 8))
    # light "basemap" grid in lon/lat
    for lon in [76.95, 76.97, 76.99, 77.01]:
        ax.axvline(lon, color="#d1d5db", lw=.8)
    for lat in [10.94, 10.96, 10.98, 11.00, 11.02]:
        ax.axhline(lat, color="#d1d5db", lw=.8)

    offsets = {  # manual label offsets (points) to avoid overlaps
        "F01": (8, 8), "F02": (8, -18), "F03": (8, 8), "F04": (-10, 12),
        "F05": (-10, -20), "F06": (8, 8), "F07": (-10, 14), "F08": (-10, -20),
        "F09": (8, -16), "F10": (-10, 6), "F11": (10, 10), "F12": (8, -16),
        "F13": (8, 6),
    }
    short = {
        "F01": "Lanka Corner", "F02": "Avinashi Rd flyover", "F03": "ARC Sivanandha Col.",
        "F04": "North Cbe flyover", "F05": "Kikani underpass", "F06": "Kaleeswara Mill",
        "F07": "Shastri Rd underpass", "F08": "Uppilipalayam flyover",
        "F09": "Kanappa Nagar", "F10": "Ukkadam flyover", "F11": "Peelamedu",
        "F12": "Singanallur", "F13": "Podanur",
    }
    for r in rows:
        ax.scatter(r["lng"], r["lat"], s=180, c=RISK_COLORS[r["risk"]],
                   edgecolors="white", linewidths=1.2, zorder=5)
        ax.text(r["lng"], r["lat"], str(r["risk"]), color="white", fontsize=9,
                fontweight="bold", ha="center", va="center", zorder=6)
        dx, dy = offsets.get(r["spot_id"], (8, 8))
        ax.annotate(short.get(r["spot_id"], r["name"]), (r["lng"], r["lat"]),
                    xytext=(dx, dy), textcoords="offset points", fontsize=9,
                    ha="left" if dx >= 0 else "right", va="center",
                    fontweight="bold",
                    bbox=dict(boxstyle="round,pad=0.25", fc="white", alpha=.85, ec="none"))

    ax.set_xlim(76.94, 77.02); ax.set_ylim(10.925, 11.02)
    ax.set_xlabel("Longitude (deg E)"); ax.set_ylabel("Latitude (deg N)")
    ax.set_title("FloodAlert Phase 2 - Coimbatore flood-prone underpasses & low points\n"
                 "Offline PNG from flood_spots.csv (13 news-sourced spots; landmark-approximate coords)",
                 fontsize=11, fontweight="bold")
    handles = [Line2D([0], [0], marker="o", color="w", markerfacecolor=v, markersize=11,
                      markeredgecolor="black", label=RISK_LABELS[k])
               for k, v in sorted(RISK_COLORS.items(), reverse=True) if k in {r["risk"] for r in rows}]
    ax.legend(handles=handles, title="Risk score", loc="lower left", framealpha=.95)
    ax.annotate("N", xy=(0.97, 0.93), xycoords="axes fraction", fontsize=14, fontweight="bold")
    ax.annotate("", xy=(0.97, 0.92), xytext=(0.97, 0.87), xycoords="axes fraction",
                arrowprops=dict(arrowstyle="->", lw=1.5))
    ax.grid(alpha=.3)
    path = os.path.join(HERE, "kepler_map.png")
    fig.savefig(path, dpi=200, bbox_inches="tight"); plt.close(fig)
    return path


def write_html(rows):
    data_js = json.dumps(rows, ensure_ascii=False)
    colors_js = json.dumps({str(k): v for k, v in RISK_COLORS.items()})
    page = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>FloodAlert Phase 2 - Coimbatore Flood Risk Map (offline interactive export)</title>
<style>
 body{{font-family:Arial,sans-serif;margin:20px;background:#f8fafc;color:#111827}}
 h1{{font-size:20px}} .sub{{color:#475569;font-size:13px;margin-bottom:12px}}
 #map{{position:relative;width:100%;height:520px;background:#e2e8f0;border:2px solid #334155;border-radius:8px;overflow:hidden}}
 .pt{{position:absolute;width:26px;height:26px;border-radius:50%;border:2px solid #fff;color:#fff;
      font-weight:bold;font-size:12px;line-height:26px;text-align:center;cursor:pointer;transform:translate(-50%,-50%)}}
 .pt:hover{{outline:3px solid #111827}}
 .lbl{{position:absolute;font-size:11px;font-weight:bold;background:rgba(255,255,255,.9);padding:1px 5px;border-radius:4px;transform:translate(14px,-50%);white-space:nowrap}}
 #panel{{margin-top:12px;background:#fff;border:1px solid #94a3b8;border-radius:8px;padding:14px;min-height:90px}}
 .legend span{{display:inline-block;width:14px;height:14px;border-radius:50%;margin:0 4px -2px 12px;border:1px solid #333}}
 table{{border-collapse:collapse;width:100%;font-size:12px;margin-top:14px;background:#fff}}
 th,td{{border:1px solid #cbd5e1;padding:5px 7px;text-align:left;vertical-align:top}}
 th{{background:#e2e8f0}}
</style></head><body>
<h1>FloodAlert Phase 2 &mdash; Coimbatore flood-prone underpasses &amp; low points</h1>
<div class="sub">Offline interactive export generated from <b>flood_spots.csv / flood_spots.geojson</b>
same data as the kepler.gl map (native kepler.gl HTML/PNG export steps: README.md).
Coordinates are landmark-approximate &mdash; verify each portal on OpenStreetMap before deployment.
Click a marker for its reason and source.</div>
<div class="legend"><b>Risk:</b>
<span style="background:{RISK_COLORS[5]}"></span>5 Very High
<span style="background:{RISK_COLORS[4]}"></span>4 High
<span style="background:{RISK_COLORS[3]}"></span>3 Medium
<span style="background:{RISK_COLORS[2]}"></span>2 Low
<span style="background:{RISK_COLORS[1]}"></span>1 Very Low</div>
<div id="map"></div>
<div id="panel"><b>Select a marker</b> to see name, risk, reason and source here.</div>
<table><tr><th>ID</th><th>Name</th><th>Lat</th><th>Lng</th><th>Risk</th><th>Reason (short)</th><th>Source</th></tr>
"""
    for r in rows:
        page += (f"<tr><td>{html.escape(r['spot_id'])}</td><td>{html.escape(r['name'])}</td>"
                 f"<td>{r['lat']}</td><td>{r['lng']}</td><td>{r['risk']}</td>"
                 f"<td>{html.escape(r['reason'][:110])}&hellip;</td><td>{html.escape(r['source'])}</td></tr>\n")
    page += f"""</table>
<script>
const DATA={data_js};
const COLORS={colors_js};
const mapEl=document.getElementById('map'), panel=document.getElementById('panel');
const lats=DATA.map(d=>d.lat), lngs=DATA.map(d=>d.lng);
const minLa=Math.min(...lats)-0.008, maxLa=Math.max(...lats)+0.008;
const minLo=Math.min(...lngs)-0.008, maxLo=Math.max(...lngs)+0.008;
function place(d){{
  const x=(d.lng-minLo)/(maxLo-minLo)*96+2, y=98-((d.lat-minLa)/(maxLa-minLa)*96+2);
  const el=document.createElement('div'); el.className='pt';
  el.style.left=x+'%'; el.style.top=y+'%'; el.style.background=COLORS[d.risk];
  el.textContent=d.risk; el.title=d.name+' (risk '+d.risk+')';
  el.onclick=()=>{{ panel.innerHTML='<b>'+d.spot_id+' - '+d.name+'</b> &nbsp;|&nbsp; Risk '+d.risk+' ('+d.risk_label+')'+
    '<br><b>Lat/Lng:</b> '+d.lat+', '+d.lng+' &nbsp;|&nbsp; <b>Type:</b> '+d.type+
    '<br><b>Reason:</b> '+d.reason+'<br><b>Source:</b> '+d.source+'<br><b>Verification:</b> '+d.verification+
    '<br><b>Coordinates:</b> '+d.coordinate_accuracy; }};
  const lb=document.createElement('div'); lb.className='lbl';
  lb.style.left=x+'%'; lb.style.top=y+'%'; lb.textContent=d.name; lb.onclick=el.onclick;
  mapEl.appendChild(el); mapEl.appendChild(lb);
}}
DATA.forEach(place);
</script></body></html>"""
    path = os.path.join(HERE, "kepler_map.html")
    with open(path, "w", encoding="utf-8") as f:
        f.write(page)
    return path


if __name__ == "__main__":
    rows = load_rows()
    assert len(rows) >= 10, "need >=10 spots"
    for r in rows:
        assert 10.8 < r["lat"] < 11.2 and 76.8 < r["lng"] < 77.2, r
        assert 1 <= r["risk"] <= 5, r
    print("GeoJSON:", write_geojson(rows))
    print("PNG:    ", write_png(rows))
    print("HTML:   ", write_html(rows))
    print(f"OK: {len(rows)} spots")

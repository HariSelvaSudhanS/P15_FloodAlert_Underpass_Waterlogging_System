#!/usr/bin/env python3
"""
FloodAlert Phase-3 SUMO builder + runner (Scenario A: open / B: closed).

What this builds (honest scope):
  A hand-built, schematic 500 m x 500 m grid network representing the Lanka
  Corner area (the highest-risk spot from Phase 2, F01), built with
  netconvert from nodes/edges XML. It is NOT an OpenStreetMap import: the
  offline build environment could not fetch OSM/Overpass data. To replace
  it with the real OSM area, follow the OSM Web Wizard steps in README.md
  and keep the same A/B commands, seed (42) and end time (1800 s).

Scenario B differs from A ONLY by the closure of the two underpass edges
(WP<->C and C<->EP, both directions) - the GUI equivalent of selecting
those edges in netedit and setting disallow="all". Same routes demand,
same seed 42, same 1800 s end time in both runs.

Usage:
  python3 build_network.py            # build networks + run both scenarios
  python3 build_network.py --skip-run # only write inputs + .net.xml files

SUMO binary discovery: $SUMO_NETCONVERT / $SUMO_HOME/bin, PATH, or the
pip package `eclipse-sumo` (used in the build sandbox).
"""
import argparse, os, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
END_S = 1800
SEED = 42

# --------------------------------------------------------------------------
# Network definition (metres, schematic Lanka Corner grid)
# --------------------------------------------------------------------------
NODES = {  # id: (x, y)
    "W": (-250, 0), "WP": (-80, 0), "C": (0, 0), "EP": (80, 0), "E": (250, 0),
    "S": (0, -250), "SC": (0, -160), "NC": (0, 160), "N": (0, 250),
    "SW": (-250, -250), "SE": (250, -250), "NW": (-250, 250), "NE": (250, 250),
    "SBW": (-80, -160), "SBE": (80, -160), "NBW": (-80, 160), "NBE": (80, 160),
}
# undirected pairs (a, b, kind)  kind: 'underpass' edges are removed in scenario B
EDGES = [
    ("W", "WP", "normal"), ("WP", "C", "underpass"), ("C", "EP", "underpass"),
    ("EP", "E", "normal"),
    ("S", "SC", "normal"), ("SC", "C", "normal"), ("C", "NC", "normal"), ("NC", "N", "normal"),
    ("SW", "S", "normal"), ("S", "SE", "normal"),
    ("NW", "N", "normal"), ("N", "NE", "normal"),
    ("SW", "W", "normal"), ("W", "NW", "normal"),
    ("SE", "E", "normal"), ("E", "NE", "normal"),
    ("SBW", "SC", "normal"), ("SC", "SBE", "normal"),      # south bypass street
    ("NBW", "NC", "normal"), ("NC", "NBE", "normal"),      # north bypass street
    ("WP", "SBW", "normal"), ("EP", "SBE", "normal"),      # portal -> south bypass
    ("WP", "NBW", "normal"), ("EP", "NBE", "normal"),      # portal -> north bypass
]

ROUTES_XML = """<?xml version="1.0" encoding="UTF-8"?>
<!-- Same demand for Scenario A and B. seed=42 splits depart times identically. -->
<routes>
    <vType id="car" length="4.5" maxSpeed="16.0" accel="2.6" decel="4.5" sigma="0.5"/>
    <vType id="bus" length="11.0" maxSpeed="11.0" accel="1.2" decel="3.5" sigma="0.5"/>
    <!-- Demand scope (controlled comparison): east-west through traffic only -
         the movement that actually uses the underpass. Cars+buses, seed 42.
         North-south background traffic is excluded in this schematic: mixing it
         into the unsignalised grid caused circular gridlock in BOTH scenarios
         (baseline travel time no longer represented free diversion), which would
         have undermined the A/B comparison. See README "Limitations". -->
    <!-- flows sorted by begin time (SUMO ignores out-of-order flows) -->
    <flow id="car_EW"  type="car" begin="0" end="1500" number="420" from="street_W_WP" to="street_EP_E"/>
    <flow id="car_WE"  type="car" begin="0" end="1500" number="420" from="street_E_EP" to="street_WP_W"/>
    <flow id="bus_EW"  type="bus" begin="60" end="1500" number="36"  from="street_W_WP" to="street_EP_E"/>
    <flow id="bus_WE"  type="bus" begin="60" end="1500" number="36"  from="street_E_EP" to="street_WP_W"/>
</routes>
"""


def find_tool(name):
    env = os.environ.get("SUMO_" + name.upper())
    if env and os.path.exists(env):
        return env
    found = shutil.which(name)
    if found:
        return found
    sumo_home = os.environ.get("SUMO_HOME")
    if sumo_home:
        cand = os.path.join(sumo_home, "bin", name + (".exe" if os.name == "nt" else ""))
        if os.path.exists(cand):
            return cand
    try:  # pip package eclipse-sumo (build sandbox)
        import sumo as _sumo_pkg
        cand = os.path.join(os.path.dirname(_sumo_pkg.__file__), "bin", name)
        if os.path.exists(cand):
            return cand
    except Exception:
        pass
    return None


def write_nodes(path):
    with open(path, "w") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<nodes>\n')
        for jid, (x, y) in NODES.items():
            f.write(f'    <node id="{jid}" type="priority" x="{x:.1f}" y="{y:.1f}"/>\n')
        f.write("</nodes>\n")


def write_edges(path, include_underpass):
    with open(path, "w") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<edges>\n')
        for a, b, kind in EDGES:
            if kind == "underpass" and not include_underpass:
                continue
            for frm, to in ((a, b), (b, a)):
                tag = "underpass" if kind == "underpass" else "street"
                f.write(f'    <edge id="{tag}_{frm}_{to}" from="{frm}" to="{to}" '
                        f'numLanes="2" speed="13.9" priority="1"/>\n')
        f.write("</edges>\n")


def write_sumocfg(path, prefix):
    with open(path, "w") as f:
        f.write(f"""<?xml version="1.0" encoding="UTF-8"?>
<!-- FloodAlert Phase 3 Scenario {prefix} - generated by build_network.py.
     Network: schematic Lanka Corner grid (netconvert from nodes/edges XML),
     NOT an OSM import - see Phase3 README.md for the OSM Web Wizard variant. -->
<configuration>
    <input>
        <net-file value="net.net.xml"/>
        <route-files value="routes.rou.xml"/>
    </input>
    <time>
        <begin value="0"/>
        <end value="{END_S}"/>
    </time>
    <output>
        <tripinfo-output value="{prefix}_tripinfo.xml"/>
        <summary-output value="{prefix}_summary.xml"/>
    </output>
    <random_number>
        <seed value="{SEED}"/>
    </random_number>
    <processing>
        <time-to-teleport value="-1"/>
    </processing>
</configuration>
""")


def build_scenario(name, prefix, include_underpass, netconvert):
    folder = os.path.join(HERE, name)
    os.makedirs(folder, exist_ok=True)
    write_nodes(os.path.join(folder, "nodes.nod.xml"))
    write_edges(os.path.join(folder, "edges.edg.xml"), include_underpass)
    with open(os.path.join(folder, "routes.rou.xml"), "w") as f:
        f.write(ROUTES_XML)
    write_sumocfg(os.path.join(folder, "osm.sumocfg"), prefix)
    if netconvert:
        cmd = [netconvert, "--node-files", "nodes.nod.xml", "--edge-files", "edges.edg.xml",
               "--output-file", "net.net.xml", "--no-turnarounds", "true"]
        print("+", " ".join(cmd), f"(cwd={folder})")
        r = subprocess.run(cmd, cwd=folder, capture_output=True, text=True)
        out_file = os.path.join(folder, "net.net.xml")
        # In a normal SUMO install this exits 0. In the offline build sandbox the
        # pip SUMO binary segfaults on *exit* (stubbed X/GL libs) after printing
        # "Success." and writing a complete net file - so validate the artefact.
        if r.returncode != 0:
            if os.path.exists(out_file) and "Success" in (r.stdout or ""):
                print("  NOTE: netconvert wrote a complete net file then exited "
                      f"{r.returncode} (sandbox X/GL stub quirk); artefact verified.")
            else:
                print(r.stdout); print(r.stderr)
                raise SystemExit(f"netconvert failed in {folder}")
    return folder


def run_scenario(folder, prefix, sumo):
    out = os.path.join(folder, f"{prefix}_tripinfo.xml")
    smry = os.path.join(folder, f"{prefix}_summary.xml")
    cmd = [sumo, "-c", "osm.sumocfg", "--end", str(END_S), "--seed", str(SEED),
           "--tripinfo-output", f"{prefix}_tripinfo.xml",
           "--summary-output", f"{prefix}_summary.xml",
           "--time-to-teleport", "-1"]
    print("+", " ".join(cmd), f"(cwd={folder})")
    r = subprocess.run(cmd, cwd=folder, capture_output=True, text=True)
    if r.returncode != 0:
        # Same sandbox exit-quirk tolerance as in build_scenario: accept only
        # if both outputs exist, are non-trivial and parse as XML.
        import xml.etree.ElementTree as ET
        ok = all(os.path.exists(p) and os.path.getsize(p) > 1000 for p in (out, smry))
        if ok:
            for p in (out, smry):
                ET.parse(p)
            print(f"  NOTE: sumo exited {r.returncode} after writing outputs "
                  "(sandbox X/GL stub quirk); artefacts parsed OK.")
        else:
            print(r.stdout); print(r.stderr)
            raise SystemExit(f"sumo failed in {folder}")
    for p in (out, smry):
        print("  wrote", p, os.path.getsize(p), "bytes")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--skip-run", action="store_true", help="build inputs/networks only")
    args = ap.parse_args()

    netconvert = find_tool("netconvert")
    sumo = find_tool("sumo")
    print("netconvert:", netconvert)
    print("sumo:      ", sumo)
    if not netconvert:
        print("ERROR: netconvert not found. Install Eclipse SUMO or: pip install eclipse-sumo",
              file=sys.stderr)
        return 2

    fa = build_scenario("scenario_A", "A", True, netconvert)
    fb = build_scenario("scenario_B", "B", False, netconvert)

    if args.skip_run:
        print("\nBuilt scenario_A (underpass open) and scenario_B (underpass closed).")
        print("Run manually:\n  sumo -c osm.sumocfg --end 1800 --seed 42 "
              "--tripinfo-output A_tripinfo.xml --summary-output A_summary.xml")
        return 0

    if not sumo:
        print("ERROR: sumo binary not found (netconvert found, sumo missing).", file=sys.stderr)
        return 2
    run_scenario(fa, "A", sumo)
    run_scenario(fb, "B", sumo)
    print("\nDone. Next: python3 analysis.py")
    return 0


if __name__ == "__main__":
    sys.exit(main())

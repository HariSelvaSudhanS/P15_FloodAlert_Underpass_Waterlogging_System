#!/usr/bin/env python3
"""
FloodAlert Phase-1 logic test (host-side mirror of sketch.ino).

This script does NOT run Wokwi. It executes the *same* threshold /
hysteresis / fail-safe logic as sketch.ino in Python, feeds it distance
values, and writes floodalert_log.csv. That gives an honestly labelled,
reproducible record of the logic before the student presses Play in
Wokwi (see README.md in this folder for the 4 browser tests to run there).

Run:  python3 test_logic.py
Output: floodalert_log.csv (next to this file) + PASS/FAIL per test case.
"""
import csv, os, sys

SENSOR_HEIGHT_CM = 300
WARN_CM, CLOSE_CM, REOPEN_CM = 15, 30, 25

STATE_SAFE, STATE_WARNING, STATE_CRITICAL, STATE_FAULT = 0, 1, 2, 3
NAMES = {0: "SAFE", 1: "WARNING", 2: "CRITICAL", 3: "FAULT_FAILSAFE"}


class FloodAlertLogic:
    """Line-for-line mirror of the decision logic in sketch.ino loop()."""
    def __init__(self):
        self.state = STATE_SAFE

    def step(self, distance_cm):
        """distance_cm: measured distance, or None for a sensor timeout."""
        if distance_cm is None:
            new_state = STATE_FAULT          # fail-safe: never fake 'dry'
            depth = -1
            sensor_ok = 0
        else:
            sensor_ok = 1
            depth = max(0, min(SENSOR_HEIGHT_CM, SENSOR_HEIGHT_CM - distance_cm))
            if self.state in (STATE_CRITICAL, STATE_FAULT):
                # hysteresis: stay closed until depth <= REOPEN_CM
                if depth <= REOPEN_CM:
                    new_state = STATE_WARNING if depth >= WARN_CM else STATE_SAFE
                else:
                    new_state = STATE_CRITICAL
            elif depth >= CLOSE_CM:
                new_state = STATE_CRITICAL
            elif depth >= WARN_CM:
                new_state = STATE_WARNING
            else:
                new_state = STATE_SAFE
        self.state = new_state
        barrier = "down" if new_state in (STATE_CRITICAL, STATE_FAULT) else "up"
        buzzer = "on" if new_state in (STATE_CRITICAL, STATE_FAULT) else "off"
        return depth, NAMES[new_state], barrier, buzzer, sensor_ok


def run_sequence(seq, label):
    """seq = list of (distance_cm_or_None, hold_seconds). Returns rows."""
    logic = FloodAlertLogic()
    rows, t_ms = [], 0
    for dist, hold_s in seq:
        for _ in range(max(1, int(hold_s))):   # 1 sample/second in this test
            depth, st, barrier, buzzer, ok = logic.step(dist)
            rows.append({
                "time_ms": t_ms,
                "depth_cm": depth,
                "distance_cm": "" if dist is None else dist,
                "state": st,
                "barrier": barrier,
                "buzzer": buzzer,
                "sensor_ok": ok,
                "test_case": label,
            })
            t_ms += 1000
    return rows


def main():
    cases = [
        # (label, [(distance_cm, seconds), ...],  expected_final_state)
        ("Test1_DryRoad",        [(300, 4)],                                        "SAFE"),
        ("Test2_Warning20cm",    [(280, 4)],                                        "WARNING"),
        ("Test3_Critical40cm",   [(260, 4)],                                        "CRITICAL"),
        # Hysteresis: close at 40 cm, try 28 cm (272) -> must STAY closed,
        # then 22 cm (278) -> barrier reopens (22 <= 25) but state is WARNING
        # (amber) until depth falls below 15 cm, e.g. 10 cm (290) -> SAFE.
        ("Test4_Hysteresis",     [(260, 3), (272, 3), (278, 3), (290, 3)],         None),
        ("Test5_SensorFailure",  [(260, 2), (None, 3)],                             "FAULT_FAILSAFE"),
    ]

    all_rows, failures = [], []
    for label, seq, expected in cases:
        rows = run_sequence(seq, label)
        all_rows.extend(rows)
        final = rows[-1]["state"]
        if expected and final != expected:
            failures.append(f"{label}: expected final {expected}, got {final}")
        print(f"{label:24s} final={final:14s} depth_last={rows[-1]['depth_cm']}")

    # Hysteresis-specific assertions on Test4 rows
    t4 = [r for r in all_rows if r["test_case"] == "Test4_Hysteresis"]
    at28rows = [r for r in t4 if r["distance_cm"] == 272]
    at22rows = [r for r in t4 if r["distance_cm"] == 278]
    at28 = [r["state"] for r in at28rows]
    at22 = [r["state"] for r in at22rows]
    if not (at28 and all(s == "CRITICAL" for s in at28)):
        failures.append(f"Test4 hysteresis @28cm should stay CRITICAL, got {at28}")
    # 22 cm <= REOPEN_CM (25) so barrier must be UP again; state is WARNING
    # (15 <= 22 < 30) until the water falls below 15 cm.
    if not (at22 and all(s == "WARNING" for s in at22) and
            all(r["barrier"] == "up" for r in at22rows)):
        failures.append(f"Test4 hysteresis @22cm should reopen (WARNING/barrier up), got {at22}")
    print(f"{'Test4_Hysteresis_detail':24s} @28cm={set(at28)} @22cm={set(at22)}")

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "floodalert_log.csv")
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(all_rows[0].keys()))
        w.writeheader(); w.writerows(all_rows)

    print(f"\nWrote {out} ({len(all_rows)} rows)")
    if failures:
        print("FAIL:"); [print("  -", x) for x in failures]; sys.exit(1)
    print("PASS: all logic tests (dry / warning / critical / hysteresis / sensor-failure fail-safe)")


if __name__ == "__main__":
    main()

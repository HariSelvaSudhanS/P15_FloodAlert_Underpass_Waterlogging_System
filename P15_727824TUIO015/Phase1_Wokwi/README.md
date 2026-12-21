# Phase 1 — Wokwi IoT Flood Detection System

**Deliverable D1:** Wokwi link, screenshot and `floodalert_log.csv` (Week 1)  
**Tools:** Arduino Uno on Wokwi, HC-SR04, servo barrier, LEDs, buzzer  
**Requirement:** `P15_Project_Requirements.pdf` §6 Phase 1 (Sessions 19–22)

---

## 1. What was built

A roadside unit that measures water depth under a bridge/underpass and reacts
automatically:

| Water depth | State | Green | Amber | Red | Buzzer | Barrier |
|---|---|---|---|---|---|---|
| < 15 cm | SAFE | ON | off | off | off | UP (open) |
| 15 to < 30 cm | WARNING | off | ON | off | off | UP (open) |
| ≥ 30 cm | CRITICAL | off | off | ON | ON | DOWN (closed) |
| Sensor timeout | FAULT_FAILSAFE | off | off | ON | ON | DOWN (closed) |

**Depth formula:** `water depth = sensor height (300 cm) − measured distance`

**Hysteresis:** once the barrier closes at 30 cm it stays closed until the
depth falls to **25 cm or below**. At 22 cm the barrier is allowed up again
but the unit reports WARNING (amber) until the depth is below 15 cm. This
stops the barrier chattering up/down when waves make the depth hover near 30 cm.

**Fail-safe (improvement on the college Appendix-A starter):** if the HC-SR04
ECHO pulse times out, the unit reports `depth = -1 / FAULT_FAILSAFE` and
closes the barrier. A dead sensor must never look like a dry road.

## 2. Files in this folder

| File | Purpose |
|---|---|
| `sketch.ino` | Complete Arduino program (thresholds, hysteresis, fail-safe, CSV serial logging, smooth servo) |
| `diagram.json` | Importable Wokwi circuit (paste into the `diagram.json` tab) |
| `wokwi_link.txt` | How to create/save the project and where to paste the real link |
| `test_logic.py` | Host-side Python mirror of the sketch logic — **executed and passing** (see §4) |
| `floodalert_log.csv` | Output of `test_logic.py` — labelled logic-test data, **not** a Wokwi serial copy |
| `screenshots/circuit_diagram.png` | Generated wiring schematic (not a Wokwi screenshot) |
| `screenshots/state_timeline.png` | Generated state timeline from `floodalert_log.csv` |

## 3. Wiring (authoritative — use this if a pin name differs in your Wokwi version)

| Part | Part pin | Arduino Uno pin |
|---|---|---|
| HC-SR04 | VCC | 5V |
| HC-SR04 | TRIG | D2 |
| HC-SR04 | ECHO | D3 |
| HC-SR04 | GND | GND |
| Green LED | Anode (long leg, A) | D4 |
| Amber LED | Anode (long leg, A) | D5 |
| Red LED | Anode (long leg, A) | D6 |
| Each LED | Cathode (short leg, C) → 220 Ω resistor → | GND |
| Buzzer | + (pin 1) | D8 |
| Buzzer | − (pin 2) | GND |
| Servo | PWM (signal) | D9 |
| Servo | V+ | 5V |
| Servo | GND | GND |

`diagram.json` encodes exactly this table. Servo pin names `PWM / V+ / GND`
and HC-SR04 pin names `VCC / TRIG / ECHO / GND` are the current Wokwi names.

## 4. Verification status — read this before claiming a test passed

| Check | Status | Evidence |
|---|---|---|
| Arduino logic (thresholds, hysteresis, fail-safe) | ✅ **Executed & PASS** | `python3 test_logic.py` — 5 cases, see below |
| `diagram.json` structure | ✅ Valid JSON, pin table matches §3 | `json.tool` check in Phase 4 validation |
| `sketch.ino` syntax | ⚠️ Brace/paren balanced; compile in Wokwi/Arduino IDE (step 3) | No Arduino toolchain in the offline build sandbox |
| Wokwi browser run + screenshot + share link | ⏳ **Manual step for the student** | `wokwi_link.txt` (5-minute steps) |

`test_logic.py` mirrors the decision logic of `sketch.ino` exactly and feeds
it sensor distances. Its passing output is real executed evidence for the
*logic*, but it is **not** claimed as a Wokwi run.

### The 4 college tests (run these in Wokwi, and in `test_logic.py` they pass)

| Test | Slider distance | Depth | Expected |
|---|---|---|---|
| 1 Dry road | 300 cm | 0 cm | SAFE — green, barrier up |
| 2 Warning | 280 cm | 20 cm | WARNING — amber (15 cm boundary is 285 cm) |
| 3 Critical | 260 cm | 40 cm | CRITICAL — red, buzzer, barrier down |
| 4 Hysteresis | 260 → 272 → 278 → 290 cm | 40 → 28 → 22 → 10 cm | stays closed at 28 cm; reopens at 22 cm (WARNING); SAFE at 10 cm |
| 5 (extra) Sensor failure | disconnect ECHO / no echo | unknown | FAULT_FAILSAFE — red, buzzer, barrier down |

> Note on college Test 4 wording: the PDF says “raise the distance to 278 cm.
> The barrier stays closed until the water is clearly lower… then set 290 cm
> to reopen.” With a 25 cm reopen threshold, 278 cm (22 cm depth) already
> satisfies depth ≤ 25 cm, so the barrier *may* reopen there (in WARNING).
> The 272 cm (28 cm) step above demonstrates the “stays closed near the
> threshold” behaviour explicitly.

## 5. How to run in Wokwi (D1 checklist)

1. `wokwi.com/projects/new/arduino-uno`, sign in, rename `FloodAlert_727824TUIO015`.
2. Paste `sketch.ino` into the code tab; paste `diagram.json` into the diagram tab.
3. Press ▶ Start Simulation. (If a library error appears, the sketch only needs
   the built-in `Servo` library — use Library Manager → `+` → Servo.)
4. Click the HC-SR04, move the distance slider through Tests 1–4 above.
5. Open Serial Monitor (9600 baud). Copy the CSV lines into
   `floodalert_log.csv` for your submission copy.
6. Screenshot the circuit in CRITICAL (red + barrier down) to `screenshots/`.
7. Save → Share → paste the link into `wokwi_link.txt`.

## 6. Serial log format

```
time_ms,depth_cm,distance_cm,state,barrier,buzzer,sensor_ok
12345,40,260,CRITICAL,down,on,1
```

In Excel: filter `state_change` rows (or all rows) and list the depth at which
each state change happened — that table is reproduced in Phase 4 `results.csv`.

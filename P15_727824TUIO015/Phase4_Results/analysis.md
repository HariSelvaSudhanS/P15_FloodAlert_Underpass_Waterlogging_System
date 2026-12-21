# Phase 4 — Results and Analysis (D4)

*All numbers below come from the executed files of Phases 1–3*
(`floodalert_log.csv` logic test, `flood_spots.csv`, SUMO `summary_metrics.csv`).
*Cost figures are labelled estimates, not quotations. Charts are in `charts/`.*

## 1. Water-level detection performance (Phase 1)

Logic-test outcomes (`Phase1_Wokwi/test_logic.py`, mirroring `sketch.ino`):

| Test | Final state | Depth | Barrier | Buzzer |
|---|---|---|---|---|
| Test1_DryRoad | SAFE | 0 cm | up | off |
| Test2_Warning20cm | WARNING | 20 cm | up | off |
| Test3_Critical40cm | CRITICAL | 40 cm | down | on |
| Test4_Hysteresis | SAFE | 10 cm | up | off |
| Test5_SensorFailure | FAULT_FAILSAFE | -1 cm | down | on |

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

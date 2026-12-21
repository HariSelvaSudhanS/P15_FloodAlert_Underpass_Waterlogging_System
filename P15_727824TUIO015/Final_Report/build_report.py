#!/usr/bin/env python3
"""
Build FloodAlert final deliverables (D5) from the executed phase outputs:
  FloodAlert_Report.pdf   (ReportLab, ~12 pages A4)
  FloodAlert_Report.docx  (python-docx, same content)
  FloodAlert_Presentation.pptx (python-pptx, 12 slides)

Numbers are read from ../Phase3_SUMO/summary_metrics.csv,
../Phase2_Kepler/flood_spots.csv and ../Phase4_Results/results.csv /
analysis.py cost items - edit those files, re-run this script, and the
report updates. Images are the generated figures in Phases 1-4 (each is
captioned as a generated diagram/chart, never as a Wokwi/kepler/SUMO-GUI
screenshot).

Run:  python3 build_report.py     (needs reportlab, python-docx, python-pptx)
"""
import csv, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # P15_727824TUIO015


def read_csv(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


P3 = {r["metric"]: r for r in read_csv(os.path.join(ROOT, "Phase3_SUMO", "summary_metrics.csv"))}
SPOTS = read_csv(os.path.join(ROOT, "Phase2_Kepler", "flood_spots.csv"))
sys.path.insert(0, os.path.join(ROOT, "Phase4_Results"))
import importlib.util
_spec = importlib.util.spec_from_file_location("p4", os.path.join(ROOT, "Phase4_Results", "analysis.py"))
_p4 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(_p4)
COST_ITEMS, CONT = _p4.COST_ITEMS, _p4.CONTINGENCY_PCT
COST_SUB = sum(q * u for _, q, u in COST_ITEMS)
COST_TOT = round(COST_SUB * (1 + CONT / 100))

A_T, B_T = P3["avg_travel_time_s"]["A_open"], P3["avg_travel_time_s"]["B_closed"]
A_L, B_L = P3["avg_time_loss_s"]["A_open"], P3["avg_time_loss_s"]["B_closed"]
EXTRA = round(float(B_T) - float(A_T), 2)
PCT_T = P3["avg_travel_time_s"]["pct_change"]

IMG = {
    "circuit": os.path.join(ROOT, "Phase1_Wokwi", "screenshots", "circuit_diagram.png"),
    "water": os.path.join(ROOT, "Phase4_Results", "charts", "water_level_monitoring.png"),
    "map": os.path.join(ROOT, "Phase2_Kepler", "kepler_map.png"),
    "risk": os.path.join(ROOT, "Phase4_Results", "charts", "risk_distribution.png"),
    "network": os.path.join(ROOT, "Phase3_SUMO", "screenshots", "network_diagram.png"),
    "travel": os.path.join(ROOT, "Phase4_Results", "charts", "travel_time_comparison.png"),
    "loss": os.path.join(ROOT, "Phase4_Results", "charts", "time_loss_comparison.png"),
    "done": os.path.join(ROOT, "Phase4_Results", "charts", "completed_vehicles.png"),
}

TITLE = "FloodAlert: Underpass Waterlogging Warning System"
SUB = "Stopping vehicles from driving into flooded underpasses during heavy rain"

# ---------------------------------------------------------------------------
# Shared narrative (PDF/DOCX use the same blocks)
# ---------------------------------------------------------------------------
SECTIONS = [
    ("Abstract", [
        "During heavy monsoon rain, underpasses and low points in Coimbatore fill with water within minutes. "
        "Vehicles enter the water, stall, and people have died in flooded subways in Indian cities. "
        f"This mini-project (P15) builds three linked parts. First, an Arduino roadside unit on Wokwi measures "
        "water depth with an HC-SR04 ultrasonic sensor mounted 300 cm above the road, warns drivers at 15 cm, "
        "and closes a servo barrier at 30 cm, with 25 cm hysteresis so the barrier does not chatter. "
        "Second, news-reported waterlogging at 13 named Coimbatore underpasses and low points is mapped with "
        "risk scores (1-5) for kepler.gl. Third, Eclipse SUMO simulates closing the highest-risk underpass "
        f"(Lanka Corner area): with the same demand and seed, average travel time rises from {A_T} s to {B_T} s "
        f"(+{EXTRA} s, +{PCT_T}%) when the underpass is closed and traffic diverts, while all 912 vehicles still complete their trips.",
        "The conclusion is practical: an automatic barrier costs about one extra minute per diverted vehicle in "
        "this model, which is a small price against the reported risk to life. The report recommends installing "
        "units first at the three Very High risk sites, and states clearly which checks were executed in "
        "simulation and which browser steps (Wokwi save/share, native kepler.gl export, SUMO-GUI screenshots, "
        "site photos) the student must still complete for submission.",
    ]),
    ("1. Problem Statement and Site Description", [
        "The college problem statement (P15, 23IO601) notes that underpasses and low points in Coimbatore, such as "
        "Lanka Corner and some railway underbridges, can flood within minutes. The Phase-2 news study confirms "
        "this with named incidents: two deaths were reported at Lanka Corner waterlogging in November 2023, one "
        "was an electrocution and the other a drowning, and officials said the underpass can flood within about "
        "25 minutes of 50 mm rainfall [R1, R3]. In October 2024 a private town bus was stuck in the Sivanandha "
        "Colony (ARC) railway underpass and passengers were evacuated [R4]. In May 2025 the ARC, Kanappa Nagar "
        "(Sanganoor Road) and Avinashi Road flyover underpasses were reported completely submerged and shut [R6].",
        "The engineering problem is therefore not only drainage. Even with better drains, a driver approaching "
        "an underpass during intense rain often cannot judge the water depth ahead. The system must measure the "
        "depth, warn the driver early, physically stop entry at a dangerous depth, and give traffic a planned "
        "alternative route. FloodAlert addresses that warning-and-barrier layer. It does not replace storm-drain "
        "works, which remain the Corporation's larger infrastructure task.",
    ]),
    ("2. Project Objectives (CO and Bloom's Mapping)", [
        "By the end of this project the student will: (1) build a water-depth sensor with warning lights and an "
        "automatic barrier in Wokwi (CO5, K3/K6); (2) set safe warning and closing depths with hysteresis "
        "(CO6, K4); (3) map flood-prone underpasses and low points in kepler.gl (CO6, K4); (4) simulate the "
        "traffic diversion when the underpass closes in SUMO (CO4, K3/K4); and (5) recommend a city flood-alert "
        "network with costs (CO6, K5). These are exactly the five objectives in the college PDF and the five "
        "evaluation criteria (site study 5, Wokwi 13, kepler.gl 11, SUMO 11, analysis 6, report/demo 4 = 50 marks).",
    ]),
    ("3. Existing System", [
        "At present, Coimbatore manages these sites mainly by reactive pumping: the Corporation places motor "
        "pumps and generators at known underpasses during the monsoon and clears drains before rain [R2, R7]. "
        "This helps remove water after it collects, but it does not reliably stop a vehicle from entering a "
        "newly flooded subway, and it depends on crews reaching the site in time. Expert teams have been asked "
        "to study long-term drainage for the worst spots [R1]. FloodAlert complements pumping and drainage:"
        " it detects depth continuously, warns before the road becomes dangerous, and closes entry automatically.",
    ]),
    ("4. Proposed System and System Architecture", [
        "The proposed system has four layers. The sensing layer is an HC-SR04 ultrasonic sensor fixed 300 cm "
        "above the road; depth = 300 cm minus measured distance. The control layer is an Arduino Uno running "
        "threshold logic with hysteresis and sensor-failure fail-safe. The driver layer is green/amber/red LEDs, "
        "a buzzer and a servo barrier - plus, in a field deployment, advance signs before the portal. The city "
        "layer is information: the Phase-2 risk map prioritises installations, and the Phase-3 SUMO result "
        "estimates the delay cost of closure so the traffic control room can plan diversion signing.",
        "Data flow: sensor distance -> Arduino depth calculation -> state (SAFE/WARNING/CRITICAL/FAULT) -> "
        "LEDs/buzzer/barrier + CSV serial log. In future work (Section 9) the same state can be sent by GSM to "
        "a control room dashboard, but that link is not claimed as built in this mini-project.",
    ]),
    ("5. Hardware Components and Circuit Connections", [
        "Components: Arduino Uno, HC-SR04 ultrasonic sensor, green/amber/red LEDs each with a 220 ohm resistor, "
        "a servo motor for the barrier, and a buzzer. Wiring: HC-SR04 VCC to 5V, TRIG to D2, ECHO to D3, GND to "
        "GND; LEDs anode to D4/D5/D6 with cathode through 220 ohm to GND; buzzer signal to D8; servo PWM to D9, "
        "V+ to 5V, GND to GND. Figure 1 is the generated wiring schematic for this table. The importable Wokwi "
        "circuit is Phase1_Wokwi/diagram.json and the program is Phase1_Wokwi/sketch.ino.",
    ]),
    ("6. Phase 1 - Wokwi Implementation and Threshold Logic", [
        "Thresholds follow the college specification. Below 15 cm the unit is SAFE (green, barrier up). From "
        "15 cm to below 30 cm it is WARNING (amber, barrier still up). At 30 cm and above it is CRITICAL (red, "
        "buzzer on, barrier down). Hysteresis is essential: once closed at 30 cm, the barrier stays down until "
        "the depth falls to 25 cm or below. A depth sample sequence 40 -> 28 -> 22 -> 10 cm therefore gives "
        "CRITICAL (down) -> CRITICAL (still down at 28 cm) -> WARNING (barrier may reopen at 22 cm) -> SAFE. "
        "Figure 2 shows this executed logic-test sequence.",
        "Two robustness features are added to the college starter code. First, the distance is the median of "
        "three HC-SR04 samples, rejecting single spikes. Second, if the ECHO pulse times out, the unit enters "
        "FAULT_FAILSAFE (red + buzzer + barrier down) instead of reporting a false dry road. The host-side "
        "Python mirror of the sketch logic (Phase1_Wokwi/test_logic.py) was executed here and passes five cases: "
        "dry road (300 cm, SAFE), warning (280 cm, 20 cm, WARNING), critical (260 cm, 40 cm, CRITICAL), "
        "hysteresis, and sensor failure (FAILSAFE). The Wokwi browser run itself - pressing Play, moving the "
        "slider, taking the screenshot and saving the share link - is a manual student step documented in "
        "Phase1_Wokwi/wokwi_link.txt; this report does not claim it as already done.",
    ]),
    ("7. Phase 2 - Flood Risk Mapping (kepler.gl)", [
        "Thirteen named Coimbatore locations were collected because published reports describe waterlogging, "
        "submergence, closure or routine pump deployment at each one [R1-R8]. Each row in flood_spots.csv has "
        "name, latitude, longitude, a 1-5 risk score, the reason for that score, and its source. The three "
        "Very High risk (5) sites are Lanka Corner underpass, Avinashi Road flyover underpass and the ARC "
        "railway underpass at Sivanandha Colony. Six sites score 4 (High), three score 3 (Medium) and one "
        "comparator low point, Podanur, scores 2 (Low). No site scored 1 in this selected sample.",
        "Coordinates are landmark-approximate (about 200-500 m) and are labelled as such in every CSV row; they "
        "must be refined on OpenStreetMap before any installation. The offline PNG and HTML maps in Phase2 were "
        "generated from the same CSV/GeoJSON data (Figure 3). The native kepler.gl steps are: Add Data To Map "
        "with flood_spots.csv (columns lat/lng are auto-placed), Point layer coloured by risk, tooltip showing "
        "name/risk/reason/source, an optional OSM tunnel=yes layer from Overpass Turbo, then Share -> Export "
        "Image (PNG) and Export Map (HTML).",
    ]),
    ("8. Phase 3 - SUMO Traffic Simulation", [
        "Phase 3 models the highest-risk site, the Lanka Corner area, in Eclipse SUMO. Scenario A is the "
        "underpass open; Scenario B closes the two underpass edges in both directions (the netedit equivalent "
        "of disallow = all), forcing traffic onto north and south bypass streets (Figure 4). Both scenarios use "
        "the identical network (except the closure), identical demand and random seed 42 for 1800 s. Demand is "
        "912 east-west through vehicles: 840 cars and 72 buses. East-west traffic is used because it is the "
        "movement that actually uses the underpass; mixing north-south traffic into this small unsignalised "
        "schematic caused gridlock in both scenarios during testing and would have hidden the closure effect.",
        f"The executed result (SUMO 1.29.0, headless) is: Scenario A average travel time {A_T} s, average time loss "
        f"{A_L} s; Scenario B {B_T} s and {B_L} s. Closing the underpass therefore adds {EXTRA} s per vehicle "
        f"(+{PCT_T}%), increases time loss by {P3['avg_time_loss_s']['difference_B_minus_A']} s, and lengthens the average route by "
        f"{P3['avg_route_length_m']['difference_B_minus_A']} m, while vehicle completions stay at 912 in both scenarios with zero teleports. "
        "In plain words: nobody is removed from the model, but every diverted driver pays about one extra minute. "
        "The network here is a hand-built schematic grid, not an OSM import; the README in Phase3 gives the "
        "SUMO-GUI/OSM Web Wizard steps to reproduce or upgrade it on a lab PC.",
    ]),
    ("9. Phase 4 - Results, Cost Estimation and Recommendation", [
        f"Detection works as specified in the logic test (Section 6). Mapping gives a clear installation order: "
        f"the three risk-5 sites first, then the six risk-4 underpasses. An indicative field unit costs about "
        f"Rs {COST_TOT:,} including 10% contingency (subtotal Rs {COST_SUB:,}; barrier arm/pole, battery-backed supply and "
        f"installation labour dominate). Three priority sites cost about Rs {COST_TOT*3:,}; all 13 sampled spots about "
        f"Rs {COST_TOT*13:,}, excluding central monitoring (about Rs 75,000 one-time estimate) and excluding civil drainage.",
        "Is the SUMO delay acceptable? Compared with the Phase-2 evidence - deaths at Lanka Corner and a bus "
        "evacuated from a flooded underpass - about one minute per diverted vehicle is acceptable, provided "
        "drivers are told before the portal. The barrier must be the last message, not the first: advance signs "
        "100-200 m upstream, a diversion sign at the portal, and feeds to maps/radio/control room should be part "
        "of any real deployment. Hysteresis matters because real water surfaces oscillate; without it the barrier"
        " would repeatedly open and close near 30 cm and drivers would lose trust in the signal.",
    ]),
    ("10. Advantages, Limitations and Honest Status", [
        "Advantages: early warning at 15 cm before the road is impassable; automatic closure at 30 cm; no "
        "dependence on a guard being present; a logged CSV record of every state change; a risk map so funds "
        "go to the correct portals first; and a measured diversion cost instead of a guess. Limitations: "
        "ultrasonic accuracy in heavy rain and splash; landmark-approximate map coordinates; a schematic SUMO "
        "network with one seed and no signal control; indicative costs; and no field trial.",
        "Executed and evidenced in this repository: the Phase-1 logic test (5 cases PASS), the Phase-2 dataset "
        "checks and offline maps, both SUMO runs (XML/CSV outputs committed), and the Phase-4 charts/workbook. "
        "Still manual for the student before submission: (a) run Wokwi in a browser, save/share the project, "
        "paste the link into wokwi_link.txt and take the CRITICAL-state screenshot; (b) do the native "
        "kepler.gl export and a kepler screenshot, and fetch the OSM tunnel=yes layer via Overpass; "
        "(c) take SUMO-GUI screenshots of Scenarios A and B; (d) add dated site photos if the examiner expects "
        "them. Generated diagrams in this report are labelled as such and must not be presented as tool screenshots.",
    ]),
    ("11. Conclusion and Future Enhancements", [
        "FloodAlert meets the P15 brief as a simulation-stage system: it senses depth, warns, closes with "
        "hysteresis, fails safe, maps where to install, and prices the diversion. Future enhancements, in order "
        "of value: (1) refine coordinates on OSM and repeat SUMO on the real Lanka Corner geometry with "
        "north-south demand and signals, several seeds; (2) add a rain gauge (potentiometer in Wokwi) for "
        "earlier warning during intense rain and a relay-started drainage pump at 10 cm; (3) replace the bench "
        "servo with a rated barrier actuator, battery/solar supply and IP65 enclosure for a field pilot at "
        "Lanka Corner; (4) send state changes by GSM/LoRa to the control room dashboard and public apps; "
        "(5) add a staff gauge camera check so ultrasonic drift is caught in service.",
    ]),
]

REFERENCES = [
    ("R1", "Times of India (7 Nov 2023). Experts roped in to solve waterlogging in underpasses. Lists Avinashi Road flyover, Lanka Corner, North Coimbatore flyover, Kikani, Kaleeswara Mill and ARC sites; two Lanka Corner deaths.",
     "https://timesofindia.indiatimes.com/city/coimbatore/experts-roped-in-to-solve-waterlogging-in-underpasses/articleshow/105026844.cms"),
    ("R2", "Times of India (24 Oct 2024). Coimbatore prevents waterlogging: effective measures keep underpasses dry after heavy rain. Pump/drain arrangements at ARC, North Coimbatore, Lanka Corner, Avinashi Road, Kikani.",
     "https://timesofindia.indiatimes.com/city/coimbatore/coimbatore-prevents-waterlogging-effective-measures-keep-underpasses-dry-after-heavy-rain/article114518315.cms"),
    ("R3", "The Hindu (2 Nov 2023). Aged man drowns in accumulated rainwater at Lanka Corner underpass after downpour in Coimbatore city.",
     "https://www.thehindu.com/news/cities/Coimbatore/aged-man-drowns-in-accumulated-rainwater-at-lanka-corner-underpass-after-downpour-in-coimbatore-city/article67488997.ece"),
    ("R4", "The Hindu (13 Oct 2024). Heavy rain inundates underpasses in Coimbatore. Bus stuck at Sivanandha Colony; Peelamedu and Ramanathapuram most affected.",
     "https://www.thehindu.com/news/cities/Coimbatore/heavy-rains-inundate-underpasses-in-coimbatore/article68749811.ece"),
    ("R5", "The Hindu (16 May 2024). Coimbatore Corporation must implement pre-emptive measures ahead of heavy rain, say experts. Critical flooded locations incl. Shastri Road, Sivananda Colony, Ukkadam flyover, Avinashi Road subway.",
     "https://www.thehindu.com/news/cities/Coimbatore/coimbatore-corporation-must-implement-pre-emptive-measures-ahead-of-heavy-rain-say-experts/article68182774.ece"),
    ("R6", "The New Indian Express (19 May 2025). Heavy rains throw life out of gear in Coimbatore. ARC, Kanappa Nagar and Avinashi Road underpasses submerged and shut.",
     "https://www.newindianexpress.com/states/tamil-nadu/2025/May/19/heavy-rains-throw-life-out-of-gear-in-coimbatore-2"),
    ("R7", "The Hindu (10 Jun 2026). Coimbatore gets ready to face monsoon. Pumps at Lanka Corner, Uppilipalayam, Kikani School and Kaleeswara Mill underpasses.",
     "https://www.thehindu.com/news/cities/Coimbatore/coimbatore-gets-ready-to-face-monsoon/article71085125.ece"),
    ("R8", "The Hindu (18 Oct 2019). Rain hits normal life in Coimbatore. GM Nagar, Ukkadam homes inundated.",
     "https://www.thehindu.com/news/cities/Coimbatore/rain-hits-normal-life-in-coimbatore/article29739045.ece"),
    ("R9", "Sri Krishna College of Technology. P15 Project Requirements: FloodAlert - Underpass Waterlogging Warning System (23IO601, Smart Cities and Sustainable Technologies). Original PDF preserved in Final_Report/P15_Project_Requirements.pdf.",
     "see repository Final_Report/P15_Project_Requirements.pdf"),
    ("R10", "Eclipse SUMO 1.29.0 documentation and tools (netconvert, sumo, xml2csv). eclipse.dev/sumo.",
     "https://eclipse.dev/sumo"),
    ("R11", "kepler.gl documentation (demo, data import, layers, export PNG/HTML). kepler.gl/demo.",
     "https://kepler.gl/demo"),
    ("R12", "Wokwi Arduino simulator documentation (diagram.json, parts and pins). wokwi.com/arduino.",
     "https://wokwi.com/arduino"),
    ("R13", "OpenStreetMap and Overpass Turbo (tunnel=yes query, GeoJSON export). overpass-turbo.eu.",
     "https://overpass-turbo.eu"),
]

FIGURES = [  # (image key, caption, width_fraction_of_page)
    ("circuit", "Figure 1 - Generated wiring schematic (Phase 1). LED cathodes go through 220 ohm resistors to GND. This is a generated diagram, not a Wokwi screenshot."),
    ("water", "Figure 2 - Water-depth hysteresis sequence from the executed Phase-1 logic test (40 -> 28 -> 22 -> 10 cm). Barrier stays down at 28 cm, reopens at <=25 cm."),
    ("map", "Figure 3 - Offline risk map generated from flood_spots.csv (13 news-sourced spots). Coordinates are landmark-approximate; refine on OSM. Native kepler.gl PNG export is a manual step."),
    ("network", "Figure 4 - Generated schematic of the SUMO grid: Scenario A (underpass open) vs Scenario B (underpass edges closed, both directions). Not a SUMO-GUI screenshot."),
    ("travel", f"Figure 5 - Average travel time, SUMO A ({A_T} s) vs B ({B_T} s): +{EXTRA} s (+{PCT_T}%). Executed runs, seed 42."),
    ("loss", "Figure 6 - Average time loss, SUMO A vs B (executed runs)."),
    ("done", "Figure 7 - Vehicles completed: 912 in both scenarios (executed runs). Closure costs time, not completions, in this model."),
]


# ---------------------------------------------------------------------------
# PDF (ReportLab)
# ---------------------------------------------------------------------------
def build_pdf(path):
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import mm
    from reportlab.lib import colors
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
    from reportlab.platypus import (BaseDocTemplate, Frame, Image, PageTemplate,
                                    Paragraph, Spacer, Table, TableStyle, PageBreak)
    from reportlab.pdfgen import canvas as pdfcanvas
    import html as htmllib

    ss = getSampleStyleSheet()
    title_st = ParagraphStyle("t", parent=ss["Title"], fontSize=24, leading=30, alignment=TA_CENTER)
    sub_st = ParagraphStyle("s", parent=ss["Title"], fontSize=14, leading=19, alignment=TA_CENTER, textColor=colors.HexColor("#334155"))
    h1 = ParagraphStyle("h1", parent=ss["Heading1"], fontSize=14, leading=17, spaceBefore=14, spaceAfter=6,
                        textColor=colors.HexColor("#1e3a5f"))
    body = ParagraphStyle("b", parent=ss["BodyText"], fontSize=10.5, leading=15, alignment=TA_JUSTIFY, spaceAfter=7)
    cap = ParagraphStyle("c", parent=ss["BodyText"], fontSize=8.5, leading=11, alignment=TA_CENTER,
                         textColor=colors.HexColor("#475569"), spaceBefore=3, spaceAfter=10)
    small = ParagraphStyle("sm", parent=body, fontSize=9, leading=12.5)

    class FooterCanvas(pdfcanvas.Canvas):
        def __init__(self, *a, **k):
            super().__init__(*a, **k); self._saved = []
        def showPage(self):
            self._saved.append(dict(self.__dict__)); self._startPage()
        def save(self):
            n = len(self._saved)
            for st in self._saved:
                self.__dict__.update(st); self.draw_footer(n); super().showPage()
            super().save()
        def draw_footer(self, total):
            if self._pageNumber == 1:
                return
            self.setFont("Helvetica", 8); self.setFillColor(colors.HexColor("#64748b"))
            self.drawCentredString(A4[0]/2, 14*mm,
                                   f"FloodAlert (P15) - 727824TUIO015 - Page {self._pageNumber} of {total}")

    doc = BaseDocTemplate(path, pagesize=A4, leftMargin=20*mm, rightMargin=20*mm,
                          topMargin=18*mm, bottomMargin=20*mm,
                          title=TITLE, author="HARI SELVA SUDHAN S (727824TUIO015)")
    frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="f")
    doc.addPageTemplates([PageTemplate(id="p", frames=[frame])])
    W = doc.width
    story = []

    # Title page
    story += [Spacer(1, 26*mm), Paragraph("SRI KRISHNA COLLEGE OF TECHNOLOGY", sub_st), Spacer(1, 4*mm),
              Paragraph("Kovaipudur, Coimbatore - 641 042", sub_st), Spacer(1, 14*mm),
              Paragraph(TITLE, title_st), Spacer(1, 6*mm), Paragraph(SUB, sub_st), Spacer(1, 18*mm)]
    info = [["Project ID", "P15 - Smart City Mini Project"],
            ["Course", "23IO601 - Smart Cities and Sustainable Technologies"],
            ["Department", "B.E. Computer Science and Engineering (IoT)"],
            ["Student", "HARI SELVA SUDHAN S"],
            ["Register Number", "727824TUIO015"],
            ["Tools", "Arduino on Wokwi | kepler.gl | Eclipse SUMO"]]
    t = Table([[Paragraph(f"<b>{a}</b>", body), Paragraph(b, body)] for a, b in info], colWidths=[52*mm, 105*mm])
    t.setStyle(TableStyle([("BOX", (0, 0), (-1, -1), .7, colors.HexColor("#334155")),
                           ("INNERGRID", (0, 0), (-1, -1), .4, colors.HexColor("#cbd5e1")),
                           ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#e2e8f0")),
                           ("VALIGN", (0, 0), (-1, -1), "MIDDLE")]))
    story += [t, Spacer(1, 16*mm),
              Paragraph("Simulation-stage project. Executed results and outstanding manual browser steps are "
                        "stated honestly in Section 10. Generated diagrams are labelled and are not presented "
                        "as Wokwi / kepler.gl / SUMO-GUI screenshots.", cap), PageBreak()]

    def add_fig(key, caption, width_mm=158):
        if os.path.exists(IMG[key]):
            story.append(Image(IMG[key], width=width_mm*mm, height=width_mm*mm*0.55, kind="proportional"))
            story.append(Paragraph(caption, cap))

    fig_after = {"5. Hardware Components and Circuit Connections": "circuit",
                 "6. Phase 1 - Wokwi Implementation and Threshold Logic": "water",
                 "7. Phase 2 - Flood Risk Mapping (kepler.gl)": "map",
                 "8. Phase 3 - SUMO Traffic Simulation": "network"}

    for heading, paras in SECTIONS:
        story.append(Paragraph(htmllib.escape(heading), h1))
        for ptext in paras:
            story.append(Paragraph(htmllib.escape(ptext), body))
        if heading == "5. Hardware Components and Circuit Connections":
            add_fig("circuit", FIGURES[0][1])
            rows = [["Part", "Part pin", "Arduino pin"], ["HC-SR04", "VCC / TRIG / ECHO / GND", "5V / D2 / D3 / GND"],
                    ["Green LED", "Anode (A); cathode via 220 ohm to GND", "D4"],
                    ["Amber LED", "Anode (A); cathode via 220 ohm to GND", "D5"],
                    ["Red LED", "Anode (A); cathode via 220 ohm to GND", "D6"],
                    ["Buzzer", "+ / -", "D8 / GND"], ["Servo", "PWM / V+ / GND", "D9 / 5V / GND"]]
            tt = Table([[Paragraph(f"<b>{c}</b>", small) if i == 0 else Paragraph(c, small) for c in r]
                        for i, r in enumerate(rows)], colWidths=[32*mm, 72*mm, 53*mm])
            tt.setStyle(TableStyle([("BOX", (0, 0), (-1, -1), .6, colors.grey),
                                    ("INNERGRID", (0, 0), (-1, -1), .4, colors.HexColor("#cbd5e1")),
                                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#dbeafe"))]))
            story.append(Spacer(1, 3*mm)); story.append(tt); story.append(Spacer(1, 4*mm))
        if heading.startswith("6. Phase 1"):
            add_fig("water", FIGURES[1][1])
        if heading.startswith("7. Phase 2"):
            add_fig("map", FIGURES[2][1])
            rows = [["ID", "Spot", "Risk"]] + [[s["spot_id"], s["name"], f"{s['risk']} - {s['risk_label']}"] for s in SPOTS]
            tt = Table([[Paragraph(f"<b>{c}</b>", small) if i == 0 else Paragraph(htmllib.escape(c), small) for c in r]
                        for i, r in enumerate(rows)], colWidths=[14*mm, 88*mm, 55*mm])
            tt.setStyle(TableStyle([("BOX", (0, 0), (-1, -1), .6, colors.grey),
                                    ("INNERGRID", (0, 0), (-1, -1), .4, colors.HexColor("#cbd5e1")),
                                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#dbeafe")),
                                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f1f5f9")])]))
            story.append(Spacer(1, 3*mm)); story.append(tt); story.append(Spacer(1, 4*mm))
            add_fig("risk", "Figure 3b - Risk distribution of the 13 selected spots (Phase 2 data). Skewed high because spots were selected for reported waterlogging.")
        if heading.startswith("8. Phase 3"):
            add_fig("network", FIGURES[3][1])
            rows = [["KPI", "A: Open", "B: Closed", "% change"],
                    ["Avg travel time (s)", A_T, B_T, P3["avg_travel_time_s"]["pct_change"] + "%"],
                    ["Avg time loss (s)", A_L, B_L, P3["avg_time_loss_s"]["pct_change"] + "%"],
                    ["Vehicles completed", P3["vehicles_completed"]["A_open"], P3["vehicles_completed"]["B_closed"], "0%"],
                    ["Avg route length (m)", P3["avg_route_length_m"]["A_open"], P3["avg_route_length_m"]["B_closed"],
                     P3["avg_route_length_m"]["pct_change"] + "%"]]
            tt = Table([[Paragraph(f"<b>{c}</b>", small) if i == 0 else Paragraph(c, small) for c in r]
                        for i, r in enumerate(rows)], colWidths=[52*mm, 35*mm, 35*mm, 35*mm])
            tt.setStyle(TableStyle([("BOX", (0, 0), (-1, -1), .6, colors.grey),
                                    ("INNERGRID", (0, 0), (-1, -1), .4, colors.HexColor("#cbd5e1")),
                                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#dbeafe"))]))
            story.append(Spacer(1, 3*mm)); story.append(tt); story.append(Spacer(1, 4*mm))
            add_fig("travel", FIGURES[4][1], 140)
            add_fig("loss", FIGURES[5][1], 140)
            add_fig("done", FIGURES[6][1], 140)

    story.append(Paragraph("12. Cost Estimation (summary - full table in Phase4 comparison.xlsx)", h1))
    rows = [["Item", "INR"]] + [[n, f"{u:,}"] for n, q, u in COST_ITEMS] + \
           [["Subtotal", f"{COST_SUB:,}"], [f"Contingency {CONT}%", f"{COST_TOT-COST_SUB:,}"],
            [f"TOTAL per underpass unit", f"{COST_TOT:,}"]]
    tt = Table([[Paragraph(f"<b>{c}</b>", small) if i == 0 else Paragraph(htmllib.escape(c), small) for c in r]
                for i, r in enumerate(rows)], colWidths=[112*mm, 45*mm])
    tt.setStyle(TableStyle([("BOX", (0, 0), (-1, -1), .6, colors.grey),
                            ("INNERGRID", (0, 0), (-1, -1), .4, colors.HexColor("#cbd5e1")),
                            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#dbeafe")),
                            ("BACKGROUND", (0, -1), (-1, -1), colors.HexColor("#fef9c3"))]))
    story.append(tt)
    story.append(Paragraph("Indicative student estimates (Dec 2026 price level). Obtain vendor quotations before "
                           "budgeting. Excludes civil drainage works. Three priority (risk-5) sites: about "
                           f"Rs {COST_TOT*3:,}. All 13 sampled spots (units only): about Rs {COST_TOT*13:,}.", body))

    story.append(Paragraph("References", h1))
    for rid, text, url in REFERENCES:
        story.append(Paragraph(f"<b>[{rid}]</b> {htmllib.escape(text)}<br/>{htmllib.escape(url)}", small))

    story.append(Paragraph("AI-Use Declaration", h1))
    story.append(Paragraph(
        "AI assistance (Arena.ai agent mode) was used to draft and organise code, documentation and this report, "
        "to run the Python logic test and the headless Eclipse SUMO 1.29 simulations in the repository sandbox, "
        "and to generate the charts and offline map exports from the committed data files. The student must "
        "verify all content, personally complete the browser steps that require a Wokwi/kepler.gl account "
        "(Section 10), and be able to explain every threshold, map source and simulation choice in the viva. "
        "No Wokwi run, kepler.gl export, SUMO-GUI screenshot, field measurement or vendor price in this report "
        "is claimed unless the corresponding executed file is in the repository and labelled as such. "
        "The original college requirement PDF (P15_Project_Requirements.pdf) is preserved unchanged.", body))
    story.append(Spacer(1, 6*mm))
    story.append(Paragraph("Deliverables map: D1 = Phase1_Wokwi (sketch.ino, diagram.json, floodalert_log.csv, "
                           "wokwi_link.txt) + student's saved Wokwi link/screenshot. D2 = Phase2_Kepler "
                           "(flood_spots.csv/.geojson, kepler_map.png/.html) + student's native kepler export. "
                           "D3 = Phase3_SUMO scenario_A/scenario_B (executed) + student's SUMO-GUI screenshots. "
                           "D4 = Phase4_Results (results.csv, comparison.xlsx, charts). D5 = this report "
                           "(PDF/DOCX) + FloodAlert_Presentation.pptx and the 5-minute demo/viva.", body))

    doc.build(story, canvasmaker=FooterCanvas)
    print("Wrote:", path)


# ---------------------------------------------------------------------------
# DOCX
# ---------------------------------------------------------------------------
def build_docx(path):
    from docx import Document
    from docx.shared import Pt, Mm, Inches
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    doc = Document()
    for s in doc.sections:
        s.top_margin = s.bottom_margin = Mm(20); s.left_margin = s.right_margin = Mm(20)
    st = doc.styles["Normal"]; st.font.name = "Calibri"; st.font.size = Pt(11)
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("SRI KRISHNA COLLEGE OF TECHNOLOGY\nKovaipudur, Coimbatore - 641 042"); r.font.size = Pt(13)
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(TITLE); r.bold = True; r.font.size = Pt(22)
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(SUB); r.font.size = Pt(13)
    for a, b in [("Project ID", "P15 - Smart City Mini Project"),
                 ("Course", "23IO601 - Smart Cities and Sustainable Technologies"),
                 ("Department", "B.E. Computer Science and Engineering (IoT)"),
                 ("Student", "HARI SELVA SUDHAN S"), ("Register Number", "727824TUIO015"),
                 ("Tools", "Arduino on Wokwi | kepler.gl | Eclipse SUMO")]:
        doc.add_paragraph(f"{a}: {b}")
    doc.add_page_break()
    for heading, paras in SECTIONS:
        doc.add_heading(heading, level=1)
        for t in paras:
            doc.add_paragraph(t)
    doc.add_heading("Figures", level=1)
    for key, caption in FIGURES:
        if os.path.exists(IMG[key]):
            doc.add_picture(IMG[key], width=Inches(6.0))
            doc.paragraphs[-1].add_run().add_break()
            doc.add_paragraph(caption)
    doc.add_heading("SUMO Results Table", level=1)
    doc.add_paragraph(f"A (open): avg travel {A_T} s, avg time loss {A_L} s, completed {P3['vehicles_completed']['A_open']}. "
                      f"B (closed): avg travel {B_T} s, avg time loss {B_L} s, completed {P3['vehicles_completed']['B_closed']}. "
                      f"Additional delay {EXTRA} s (+{PCT_T}%).")
    doc.add_heading("Cost Estimation (summary)", level=1)
    doc.add_paragraph(f"Per-underpass field unit subtotal Rs {COST_SUB:,} + {CONT}% contingency = Rs {COST_TOT:,}. "
                      f"All 13 spots (units only): Rs {COST_TOT*13:,}. Indicative estimates - see Phase4 comparison.xlsx. "
                      "Excludes civil drainage works.")
    doc.add_heading("References", level=1)
    for rid, text, url in REFERENCES:
        doc.add_paragraph(f"[{rid}] {text} {url}")
    doc.add_heading("AI-Use Declaration", level=1)
    doc.add_paragraph("AI assistance (Arena.ai agent mode) was used to draft and organise code, documentation and "
                      "this report, to run the Python logic test and headless SUMO simulations, and to generate charts "
                      "and offline map exports from committed data. The student must verify all content, personally "
                      "complete the Wokwi/kepler.gl browser steps, SUMO-GUI screenshots and site photos listed in "
                      "Section 10, and explain all choices in the viva. No unexecuted test is claimed as executed.")
    doc.save(path)
    print("Wrote:", path)


# ---------------------------------------------------------------------------
# PPTX
# ---------------------------------------------------------------------------
def build_pptx(path):
    from pptx import Presentation
    from pptx.util import Inches, Pt
    prs = Presentation()
    prs.slide_width = Inches(13.33); prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    def slide(title, bullets, img_key=None):
        s = prs.slides.add_slide(blank)
        tx = s.shapes.add_textbox(Inches(.5), Inches(.3), Inches(12.3), Inches(.8))
        tf = tx.text_frame; tf.word_wrap = True
        p = tf.paragraphs[0]; p.text = title
        for run in p.runs: run.font.size = Pt(30); run.font.bold = True
        w = Inches(6.4) if img_key else Inches(12.3)
        tx2 = s.shapes.add_textbox(Inches(.5), Inches(1.2), w, Inches(5.8))
        tf2 = tx2.text_frame; tf2.word_wrap = True
        for i, b in enumerate(bullets):
            p = tf2.paragraphs[0] if i == 0 else tf2.add_paragraph()
            p.text = b; p.level = 0
            for run in p.runs: run.font.size = Pt(20)
            p.space_after = Pt(10)
        if img_key and os.path.exists(IMG[img_key]):
            s.shapes.add_picture(IMG[img_key], Inches(7.1), Inches(1.2), width=Inches(5.7))
        return s

    slide(TITLE, [SUB, "", "P15 | 23IO601 Smart Cities and Sustainable Technologies",
                  "HARI SELVA SUDHAN S (727824TUIO015)", "B.E. CSE (IoT), Sri Krishna College of Technology"],
          "map")
    slide("Problem - flooded underpasses kill time and lives", [
        "Lanka Corner: two deaths reported Nov 2023; floods within ~25 min of 50 mm rain",
        "ARC/Sivanandha Colony: bus stuck, passengers evacuated (Oct 2024)",
        "Avinashi Rd & Kanappa Nagar underpasses submerged and shut (May 2025)",
        "Drivers cannot judge depth ahead - warning + automatic barrier is the gap"])
    slide("Objectives (CO / Bloom's)", [
        "1. Water-depth sensor + warning lights + automatic barrier - Wokwi (CO5, K3/K6)",
        "2. Safe warning/closing depths with hysteresis (CO6, K4)",
        "3. Map flood-prone underpasses & low points - kepler.gl (CO6, K4)",
        "4. Simulate diversion when underpass closes - SUMO (CO4, K3/K4)",
        "5. Recommend a city flood-alert network with costs (CO6, K5)"])
    slide("System architecture", [
        "Sensing: HC-SR04 at 300 cm -> depth = 300 - distance",
        "Control: Arduino Uno - SAFE <15 cm | WARNING 15-29 | CRITICAL >=30 cm",
        "Driver layer: green/amber/red LEDs, buzzer, servo barrier",
        "City layer: risk map (where to install) + SUMO delay cost (how to divert)",
        "Fail-safe: sensor timeout -> red + buzzer + barrier DOWN"], "circuit")
    slide("Phase 1 - logic tests (executed Python mirror of sketch.ino)", [
        "Dry 300 cm -> SAFE (green, barrier up)",
        "280 cm (20 cm) -> WARNING (amber)",
        "260 cm (40 cm) -> CRITICAL (red, buzzer, barrier down)",
        "Hysteresis: 28 cm stays CLOSED; 22 cm reopens (WARNING); 10 cm SAFE",
        "Sensor timeout -> FAULT_FAILSAFE (never fake 'dry')",
        "Student step: run in Wokwi browser, save link + screenshot (D1)"], "water")
    slide("Phase 2 - flood risk map (13 news-sourced spots)", [
        "Risk 5: Lanka Corner, Avinashi Rd flyover, ARC Sivanandha Colony",
        "Risk 4 x6, Risk 3 x3, Risk 2 x1 (Podanur comparator)",
        "Every spot: reason + source in flood_spots.csv",
        "Coordinates landmark-approximate - refine on OSM before installing",
        "Student step: native kepler.gl PNG/HTML export (D2)"], "map")
    slide("Phase 2 - risk distribution", [
        "Skewed high BY DESIGN: spots selected because waterlogging was reported",
        "Install first at the three risk-5 portals",
        "Download: flood_spots.csv / .geojson import straight into kepler.gl"], "risk")
    slide("Phase 3 - SUMO setup (actually executed)", [
        "Scenario A: underpass open | Scenario B: underpass edges closed both ways (= disallow all)",
        "Same network, same demand, seed 42, end 1800 s, teleport OFF",
        "Demand: 912 vehicles (840 cars + 72 buses), east-west through traffic",
        "Schematic Lanka Corner grid - NOT OSM geometry (upgrade steps in README)"], "network")
    slide("Phase 3 - results: closure costs ~53 s per vehicle", [
        f"Avg travel time: {A_T} s (A) -> {B_T} s (B)  = +{EXTRA} s (+{PCT_T}%)",
        f"Avg time loss: {A_L} s -> {B_L} s",
        "Completed vehicles: 912 = 912 (0 teleports)",
        "Route length +307 m: bypass streets carry the through traffic"], "travel")
    slide("Phase 3 - time loss & completions", [
        f"Avg time loss {A_L} s -> {B_L} s (+{P3['avg_time_loss_s']['pct_change']}%)",
        "Waiting time 0 -> 12.27 s (bypass junctions)",
        "Throughput preserved - the price of closure is delay, not lost trips"], "loss")
    slide("Phase 4 - cost & recommendation", [
        f"Field unit ~Rs {COST_TOT:,} incl. 10% contingency (barrier arm, battery, labour dominate)",
        f"3 priority sites ~Rs {COST_TOT*3:,} | all 13 spots ~Rs {COST_TOT*13:,} (units only)",
        "Install first: Lanka Corner, ARC Sivanandha Colony, Avinashi Road flyover",
        "Warn drivers BEFORE the portal: advance sign + diversion sign + map/radio feeds"], "travel")
    slide("Conclusion, limitations & my remaining manual steps", [
        "Works as specified in simulation: warn 15 cm, close 30 cm, reopen <=25 cm, fail-safe",
        "Closure delay (~1 min/vehicle) is acceptable vs reported deaths - with advance signing",
        "Limitations: schematic SUMO grid, 1 seed, approximate map coords, indicative costs, no field trial",
        "To finish D1-D3 myself: Wokwi link+screenshot | kepler native export | SUMO-GUI screenshots | site photos",
        "Thank you - questions welcome"], "done")

    prs.save(path)
    print("Wrote:", path)


if __name__ == "__main__":
    build_pdf(os.path.join(HERE, "FloodAlert_Report.pdf"))
    build_docx(os.path.join(HERE, "FloodAlert_Report.docx"))
    build_pptx(os.path.join(HERE, "FloodAlert_Presentation.pptx"))

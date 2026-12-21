# 🌊 FloodAlert – Underpass Waterlogging Warning System

### Smart City Mini Project | P15

**Project Tagline:** Stopping vehicles from driving into flooded underpasses during heavy rain.

---

## 1. Project Overview

FloodAlert is an IoT-based smart city flood monitoring and underpass safety warning system.

During heavy rainfall, underpasses and low-lying roads can become flooded quickly. Vehicles entering these flooded areas may get stuck, causing accidents and loss of life.

FloodAlert aims to detect rising water levels, warn approaching drivers, automatically close the road barrier when water reaches a dangerous level, and support traffic diversion through alternative routes.

The system combines IoT sensors, automatic barrier control, geographical flood-risk mapping, and traffic simulation.

## 2. Project Objectives

- Detect water levels in underpasses using an ultrasonic sensor.
- Provide early warnings using LEDs and a buzzer.
- Automatically close the barrier when water reaches a critical level.
- Implement hysteresis to prevent frequent barrier movements.
- Identify and map flood-prone locations in Coimbatore.
- Simulate traffic diversion when an underpass is closed.
- Analyse traffic delays and recommend a smart city flood-alert network.

## 3. Technologies and Tools

| Tool | Purpose |
|---|---|
| Arduino Uno | IoT controller simulation |
| HC-SR04 | Water-level measurement |
| Servo Motor | Automatic barrier |
| LEDs | Visual warning indicators |
| Buzzer | Audio warning |
| Wokwi | IoT circuit simulation |
| kepler.gl | Flood-risk mapping |
| OpenStreetMap | Road and underpass data |
| Eclipse SUMO | Traffic diversion simulation |
| Python | Data processing and analysis |
| Excel | Results and charts |

## 4. System Architecture

The project consists of four major phases:

1. IoT-based flood detection and automatic barrier control.
2. Flood-prone location identification and mapping.
3. Traffic diversion simulation.
4. Results analysis and recommendations.

### Overall Working Process

1. The ultrasonic sensor measures the distance between the sensor and the water surface.
2. The Arduino calculates the water depth.
3. The system checks the water level against predefined thresholds.
4. LEDs and buzzer provide warnings.
5. The servo motor closes the barrier at the critical water level.
6. Flood-prone locations are visualized on a geographical map.
7. SUMO simulates alternative traffic routes when the underpass is closed.

## 5. Phase 1 – IoT Flood Detection System

**Folder:** `Phase1_Wokwi/`

### Hardware Components

- Arduino Uno
- HC-SR04 Ultrasonic Sensor
- Green LED
- Amber LED
- Red LED
- 220-ohm resistors
- Servo Motor
- Buzzer

### Pin Connections

| Component | Arduino Pin |
|---|---|
| HC-SR04 TRIG | D2 |
| HC-SR04 ECHO | D3 |
| Green LED | D4 |
| Amber LED | D5 |
| Red LED | D6 |
| Buzzer | D8 |
| Servo PWM | D9 |

### Water Level Detection

| Water Depth | Status | Action |
|---|---|---|
| Below 15 cm | Normal | Green LED ON |
| 15 cm to below 30 cm | Warning | Amber LED ON |
| 30 cm and above | Critical | Red LED, buzzer and barrier closure |

Hysteresis is implemented to prevent unnecessary opening and closing of the barrier. The barrier reopens when the water level falls to 25 cm or below.

## 6. Phase 2 – Flood-Prone Location Mapping

**Folder:** `Phase2_Kepler/`

This phase identifies flood-prone underpasses and low-lying roads in Coimbatore.

### Features

- Identify underpasses using OpenStreetMap data.
- Collect geographical coordinates.
- Assign risk scores from 1 to 5.
- Visualize locations using kepler.gl.
- Display location information and risk levels.
- Export maps in PNG and HTML formats.

### Risk Classification

- Low Risk
- Medium Risk
- High Risk

Risk scores and reasons must be documented with their supporting sources.

## 7. Phase 3 – Traffic Diversion Simulation

**Folder:** `Phase3_SUMO/`

Eclipse SUMO is used to compare traffic conditions in two scenarios.

### Scenario A – Underpass Open

- Normal traffic movement.
- Cars and buses use the underpass.
- Record travel time and time loss.

### Scenario B – Underpass Closed

- Underpass access is disabled.
- Vehicles use alternative roads.
- Record travel time and time loss.

### Comparison Metrics

- Average travel time.
- Average time loss.
- Number of completed vehicles.
- Additional traffic delay.

Use the same random seed (42) for both scenarios to support a fair comparison.

## 8. Phase 4 – Results and Analysis

**Folder:** `Phase4_Results/`

This phase analyses the outputs from the IoT, mapping and traffic simulation phases.

### Expected Outputs

- Water-level sensor logs.
- Flood-risk mapping data.
- Traffic simulation results.
- Scenario A and Scenario B comparison.
- Performance charts.
- Traffic diversion analysis.
- Cost estimation.
- City-level recommendations.

## 9. Final Report

**Folder:** `Final_Report/`

The final report includes:

1. Problem Statement and Site Description.
2. Project Objectives.
3. IoT Flood Detection System.
4. Flood-Prone Location Mapping.
5. SUMO Traffic Simulation.
6. Results and Charts.
7. Discussion and Cost Estimation.
8. Conclusion and Future Work.
9. References.
10. AI-Use Declaration.

## 10. Expected Benefits

- Early detection of waterlogging.
- Reduced risk of vehicles entering flooded underpasses.
- Automatic road barrier control.
- Better identification of flood-prone locations.
- Improved traffic diversion planning.
- Support for smart city disaster management.

## 11. Future Enhancements

- Real-time IoT sensor deployment.
- Cloud-based monitoring.
- SMS and mobile application alerts.
- Integration with traffic control rooms.
- Rainfall prediction.
- Multiple underpass monitoring.
- Emergency response integration.

## 12. Project Information

**Project:** FloodAlert – Underpass Waterlogging Warning System

**Project ID:** P15

**Course:** 23IO601 – Smart Cities and Sustainable Technologies

**Department:** B.E. Computer Science and Engineering (IoT)

**Institution:** Sri Krishna College of Technology, Coimbatore

**Student Name:** HARI SELVA SUDHAN S

**Register Number:** 727824TUIO015

---

*This project is developed as a Smart City Mini Project. Simulation outputs and sample datasets must be distinguished from real-world measurements.*
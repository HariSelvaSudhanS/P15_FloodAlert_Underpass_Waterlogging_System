// ============================================================================
// FloodAlert - Underpass Waterlogging Warning System  (P15, 23IO601)
// Student : HARI SELVA SUDHAN S (727824TUIO015)
// Tool    : Arduino on Wokwi (browser simulation) / Arduino Uno hardware
//
// WHAT IT DOES
//   An HC-SR04 ultrasonic sensor is mounted 300 cm above the road surface,
//   looking straight down at the water. The Arduino computes:
//
//       waterDepth_cm = SENSOR_HEIGHT_CM - measuredDistance_cm
//
//   SAFE     (depth <  15 cm) : Green LED on,  barrier UP (open), buzzer off
//   WARNING  (15 <= depth < 30 cm) : Amber LED on, barrier stays UP
//   CRITICAL (depth >= 30 cm) : Red LED on, buzzer on, barrier DOWN (closed)
//
// HYSTERESIS (prevents barrier "chattering" near the closing threshold)
//   Once CRITICAL closes the barrier at 30 cm, it stays closed until the
//   water falls to 25 cm or below (REOPEN_CM). So a depth oscillating
//   between 28-31 cm does not repeatedly raise/lower the barrier.
//
// FAIL-SAFE
//   If the ECHO pulse times out on 3 consecutive samples the sensor is
//   treated as FAILED and the unit goes to the safe state: Red LED +
//   buzzer + barrier CLOSED. A failed sensor must never look like a dry
//   road. (The college Appendix-A starter code returned distance=300 cm on
//   timeout, i.e. depth 0 / SAFE - this version deliberately improves that.)
//
// SERIAL LOG (CSV, 9600 baud, one line per loop while the state is logged)
//   time_ms,depth_cm,distance_cm,state,barrier,buzzer,sensor_ok
//   Copy the Serial Monitor text to a file named floodalert_log.csv.
//
// Pins: HC-SR04 TRIG=D2 ECHO=D3 | Green=D4 Amber=D5 Red=D6 | Buzzer=D8 | Servo=D9
// ============================================================================

#include <Servo.h>

Servo barrierServo;

// ---- Pin map ---------------------------------------------------------------
const int TRIG_PIN   = 2;   // HC-SR04 TRIG
const int ECHO_PIN   = 3;   // HC-SR04 ECHO
const int GREEN_PIN  = 4;   // SAFE lamp
const int AMBER_PIN  = 5;   // WARNING lamp
const int RED_PIN    = 6;   // CRITICAL / FAULT lamp
const int BUZZER_PIN = 8;   // Audible alarm (active only in CRITICAL/FAULT)
const int SERVO_PIN  = 9;   // Barrier servo PWM

// ---- Geometry & thresholds (cm) --------------------------------------------
const long SENSOR_HEIGHT_CM = 300;  // sensor fixed 3 m above road surface
const long WARN_CM          = 15;   // depth >= 15 cm  -> WARNING
const long CLOSE_CM         = 30;   // depth >= 30 cm  -> CRITICAL, barrier down
const long REOPEN_CM        = 25;   // hysteresis: reopen only at depth <= 25 cm

// ---- Servo angles ------------------------------------------------------------
const int BARRIER_OPEN_ANGLE   = 90;  // arm up   -> vehicles may pass
const int BARRIER_CLOSED_ANGLE = 0;   // arm down -> vehicles must stop

// ---- State codes -------------------------------------------------------------
const int STATE_SAFE     = 0;
const int STATE_WARNING  = 1;
const int STATE_CRITICAL = 2;
const int STATE_FAULT    = 3;  // sensor failure -> treated fail-safe

int  state           = STATE_SAFE;
int  barrierAngle    = BARRIER_OPEN_ANGLE;
int  consecutiveFaults = 0;
bool sensorOk        = true;

// ----------------------------------------------------------------------------
// Read one HC-SR04 distance in cm.
// Returns -1 on timeout (no echo) so the caller can run fail-safe logic.
// Median of 3 samples is used in loop() to reject single-sample spikes.
// ----------------------------------------------------------------------------
long readDistanceOnceCm() {
  digitalWrite(TRIG_PIN, LOW);
  delayMicroseconds(2);
  digitalWrite(TRIG_PIN, HIGH);
  delayMicroseconds(10);
  digitalWrite(TRIG_PIN, LOW);

  // 30 ms timeout: at 343 m/s, 300 cm needs ~17.5 ms round trip.
  unsigned long echoUs = pulseIn(ECHO_PIN, HIGH, 30000);
  if (echoUs == 0) return -1;          // timeout -> sensor / wiring fault
  return (long)(echoUs / 58.0);        // HC-SR04: ~58 us per cm of distance
}

// Median of the three samples (ignoring -1 faults unless all three fault).
long readDistanceMedianCm(bool &ok) {
  long s[3];
  int  valid = 0;
  for (int i = 0; i < 3; i++) {
    s[i] = readDistanceOnceCm();
    if (s[i] >= 0) valid++;
  }
  if (valid == 0) { ok = false; return -1; }
  ok = true;
  // simple sort of 3 values
  for (int i = 0; i < 3; i++)
    for (int j = i + 1; j < 3; j++)
      if (s[j] < s[i]) { long t = s[i]; s[i] = s[j]; s[j] = t; }
  return s[1];
}

// ----------------------------------------------------------------------------
// Move the barrier smoothly toward a target angle (about 60 deg/sec).
// Stepping avoids a servo jump and keeps the motion readable in Wokwi.
// ----------------------------------------------------------------------------
void moveBarrierTo(int targetAngle) {
  while (barrierAngle != targetAngle) {
    barrierAngle += (targetAngle > barrierAngle) ? 2 : -2;
    if ((targetAngle > barrierAngle && barrierAngle > targetAngle) ||
        (targetAngle < barrierAngle && barrierAngle < targetAngle)) {
      barrierAngle = targetAngle;
    }
    barrierServo.write(barrierAngle);
    delay(15);
  }
}

// ----------------------------------------------------------------------------
void applyOutputs(int newState) {
  digitalWrite(GREEN_PIN, newState == STATE_SAFE ? HIGH : LOW);
  digitalWrite(AMBER_PIN, newState == STATE_WARNING ? HIGH : LOW);
  digitalWrite(RED_PIN,   (newState == STATE_CRITICAL || newState == STATE_FAULT) ? HIGH : LOW);

  bool alarm = (newState == STATE_CRITICAL || newState == STATE_FAULT);
  if (alarm) {
    tone(BUZZER_PIN, 1200, 150);   // short beep each loop while critical
  } else {
    noTone(BUZZER_PIN);
  }

  int target = (newState == STATE_CRITICAL || newState == STATE_FAULT)
                 ? BARRIER_CLOSED_ANGLE : BARRIER_OPEN_ANGLE;
  if (target != barrierAngle) moveBarrierTo(target);
}

const char* stateName(int s) {
  switch (s) {
    case STATE_SAFE:     return "SAFE";
    case STATE_WARNING:  return "WARNING";
    case STATE_CRITICAL: return "CRITICAL";
    default:             return "FAULT_FAILSAFE";
  }
}

// ----------------------------------------------------------------------------
void setup() {
  pinMode(TRIG_PIN, OUTPUT);
  pinMode(ECHO_PIN, INPUT);
  pinMode(GREEN_PIN, OUTPUT);
  pinMode(AMBER_PIN, OUTPUT);
  pinMode(RED_PIN,   OUTPUT);
  pinMode(BUZZER_PIN, OUTPUT);

  barrierServo.attach(SERVO_PIN);
  barrierServo.write(BARRIER_OPEN_ANGLE);
  barrierAngle = BARRIER_OPEN_ANGLE;

  Serial.begin(9600);
  // CSV header - the Serial Monitor text is saved as floodalert_log.csv
  Serial.println(F("time_ms,depth_cm,distance_cm,state,barrier,buzzer,sensor_ok"));
  Serial.println(F("FloodAlert ready: SAFE<15cm WARNING 15-29cm CRITICAL>=30cm hysteresis reopen<=25cm"));
}

void loop() {
  bool ok;
  long distanceCm = readDistanceMedianCm(ok);

  long depthCm;
  int  newState;

  if (!ok) {
    // ---- Sensor-failure path ------------------------------------------------
    consecutiveFaults++;
    sensorOk = false;
    if (consecutiveFaults >= 1) {
      newState = STATE_FAULT;        // fail-safe immediately on bad sensor
    } else {
      newState = state;              // (kept for clarity; >=1 already faults)
    }
    depthCm = -1;                    // unknown depth: never report 0/dry
  } else {
    consecutiveFaults = 0;
    sensorOk = true;

    depthCm = SENSOR_HEIGHT_CM - distanceCm;
    if (depthCm < 0) depthCm = 0;    // water above / at sensor: clamp low end
    if (depthCm > SENSOR_HEIGHT_CM) depthCm = SENSOR_HEIGHT_CM;

    // ---- Thresholds with hysteresis -----------------------------------------
    if (state == STATE_CRITICAL || state == STATE_FAULT) {
      // Barrier is closed: stay closed while depth is still above 25 cm.
      newState = (depthCm <= REOPEN_CM) ? STATE_SAFE : STATE_CRITICAL;
      if (newState == STATE_SAFE && depthCm >= WARN_CM) newState = STATE_WARNING;
    } else if (depthCm >= CLOSE_CM) {
      newState = STATE_CRITICAL;
    } else if (depthCm >= WARN_CM) {
      newState = STATE_WARNING;
    } else {
      newState = STATE_SAFE;
    }
  }

  bool stateChanged = (newState != state);
  state = newState;
  applyOutputs(state);

  // ---- CSV logging (every loop; filter to event lines in Excel if desired) --
  Serial.print(millis());                 Serial.print(',');
  Serial.print(depthCm);                  Serial.print(',');
  Serial.print(distanceCm);               Serial.print(',');
  Serial.print(stateName(state));         Serial.print(',');
  Serial.print(state == STATE_CRITICAL || state == STATE_FAULT ? "down" : "up"); Serial.print(',');
  Serial.print(state == STATE_CRITICAL || state == STATE_FAULT ? "on" : "off");  Serial.print(',');
  Serial.println(sensorOk ? 1 : 0);
  if (stateChanged) {
    // Human-readable event is already in the CSV line above; this keeps the
    // brief-required "clear system status messages" in the monitor.
    Serial.print(F(">> STATUS CHANGE -> "));
    Serial.println(stateName(state));
  }

  delay(500);
}

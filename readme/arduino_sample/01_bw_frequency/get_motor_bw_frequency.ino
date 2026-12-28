/*
 * get_motor_bw_frequency.ino
 *
 * Estimate the bandwidth of a DC motor velocity response from an
 * open-loop step response (no datasheet / transfer function required).
 *
 * Method:
 *   1. Measure baseline encoder velocity for 100 ms.
 *   2. Apply a small PWM step for 600 ms.
 *   3. Log encoder velocity at 500 Hz (Ts = 2 ms).
 *   4. Extract t10, t63, t90 and dead time from the step response.
 *   5. Estimate:
 *        tau      ~= (t63 - t10) / 0.8946   (first-order model)
 *        tau      ~= t_r / 2.197
 *        f_BW     ~= 1 / (2*pi*tau)
 *        f_BW     ~= 0.35 / t_r             (t_r = t90 - t10)
 *
 * Board: STM32F4 with STM32duino core (adapt pins/PWM for your hardware).
 *
 * SAFETY:
 *   - Lift the wheel / run without load before testing.
 *   - Start with a small STEP_DUTY; use a current-limited supply if possible.
 *   - Verify motor direction and encoder counting before trusting the result.
 *
 * NOTE:
 *   This measures the OPEN-LOOP motor+driver velocity response.
 *   Closed-loop bandwidth also depends on controller gains, filters, delay,
 *   sampling time and load; measure the closed loop with a sine sweep.
 */

#include <Arduino.h>
#include <math.h>

// ======================= User configuration =======================

// Motor driver pins (change for your board/driver)
static const int PIN_MOTOR_PWM = PA8;
static const int PIN_MOTOR_IN1 = PB0;
static const int PIN_MOTOR_IN2 = PB1;

// Encoder pins (A: interrupt on CHANGE, B: direction level)
static const int PIN_ENCODER_A = PA0;
static const int PIN_ENCODER_B = PA1;
static const int ENCODER_DIR_SIGN = +1;  // use -1 if velocity sign is reversed

// Test parameters — keep STEP_DUTY small and safe!
static const int STEP_DUTY = 40;  // 0..255 (40 ~= 16% duty)
static const uint32_t STEP_DURATION_MS = 600UL;
static const uint32_t SAMPLE_PERIOD_US = 2000UL;  // 500 Hz, Ts = 2 ms
static const int PRE_SAMPLES = 50;                // 50 * 2 ms = 100 ms baseline
static const int STEP_SAMPLES =
    (int)(STEP_DURATION_MS * 1000UL / SAMPLE_PERIOD_US);
static const int FINAL_AVG_SAMPLES = STEP_SAMPLES / 10;  // last 10% = steady state

static const bool PRINT_STEP_CSV = true;  // set false to print summary only

// ======================= Internal state =======================

volatile int32_t g_encoderCount = 0;
static int32_t g_lastEncoderCount = 0;
static uint32_t g_lastSampleTimeUs = 0;

static float g_preVel[PRE_SAMPLES];
static float g_stepVel[STEP_SAMPLES];

// ======================= Encoder ISR =======================

void encoderISR() {
  // x2 decoding: count every edge on A; direction from B level.
  int32_t direction = digitalRead(PIN_ENCODER_B) ? 1 : -1;
  g_encoderCount += ENCODER_DIR_SIGN * direction;
}

// ======================= Motor driver helpers =======================

static void setMotorDuty(int duty) {
  duty = constrain(duty, 0, 255);
  digitalWrite(PIN_MOTOR_IN1, HIGH);
  digitalWrite(PIN_MOTOR_IN2, LOW);
  analogWrite(PIN_MOTOR_PWM, duty);
}

static void stopMotor() {
  analogWrite(PIN_MOTOR_PWM, 0);
  digitalWrite(PIN_MOTOR_IN1, LOW);
  digitalWrite(PIN_MOTOR_IN2, LOW);
}

// ======================= Timing / sampling helpers =======================

static void waitUntilUs(uint32_t targetUs) {
  // Safe across micros() overflow for intervals shorter than ~35 minutes.
  while ((int32_t)(micros() - targetUs) < 0) {
    // busy-wait for deterministic sampling
  }
}

static float readVelocityCountsPerSec(uint32_t nowUs) {
  noInterrupts();
  int32_t countNow = g_encoderCount;
  interrupts();

  int32_t delta = countNow - g_lastEncoderCount;
  g_lastEncoderCount = countNow;

  uint32_t dtUs = nowUs - g_lastSampleTimeUs;
  g_lastSampleTimeUs = nowUs;

  if (dtUs == 0) return 0.0f;
  return (float)delta * 1000000.0f / (float)dtUs;
}

// Find time (ms) where normalized response first reaches offsetTarget.
// Positive direction is given by sign (+1 or -1).
static float findCrossingMs(const float *v, int n, float baseline, float sign,
                            float offsetTarget, float dtMs) {
  for (int i = 0; i < n; ++i) {
    float y = (v[i] - baseline) * sign;
    if (y >= offsetTarget) {
      if (i == 0) return 0.5f * dtMs;

      float yPrev = (v[i - 1] - baseline) * sign;
      float yCur = y;
      float frac = 0.0f;
      if (yCur > yPrev) {
        frac = (offsetTarget - yPrev) / (yCur - yPrev);
        frac = constrain(frac, 0.0f, 1.0f);
      }
      // Sample i is the average velocity over ((i)*dt, (i+1)*dt),
      // so its effective timestamp is (i + 0.5)*dt.
      return ((float)(i - 1) + frac + 0.5f) * dtMs;
    }
  }
  return NAN;
}

// ======================= Bandwidth estimation =======================

static void runStepTest() {
  const float dtMs = (float)SAMPLE_PERIOD_US / 1000.0f;

  stopMotor();
  delay(1000);  // let the rotor come to rest

  // ---- 1. Baseline measurement ----
  uint32_t tick = micros();
  noInterrupts();
  g_lastEncoderCount = g_encoderCount;
  interrupts();
  g_lastSampleTimeUs = tick;

  for (int i = 0; i < PRE_SAMPLES; ++i) {
    tick += SAMPLE_PERIOD_US;
    waitUntilUs(tick);
    uint32_t now = micros();
    g_preVel[i] = readVelocityCountsPerSec(now);
  }

  float baselineSum = 0.0f;
  for (int i = 0; i < PRE_SAMPLES; ++i) baselineSum += g_preVel[i];
  float baseline = baselineSum / PRE_SAMPLES;

  float variance = 0.0f;
  for (int i = 0; i < PRE_SAMPLES; ++i) {
    float d = g_preVel[i] - baseline;
    variance += d * d;
  }
  float noiseStd = sqrtf(variance / PRE_SAMPLES);

  // ---- 2. Apply PWM step ----
  tick += SAMPLE_PERIOD_US;
  waitUntilUs(tick);
  noInterrupts();
  g_lastEncoderCount = g_encoderCount;
  interrupts();
  g_lastSampleTimeUs = micros();  // start velocity integration at command time
  setMotorDuty(STEP_DUTY);

  // ---- 3. Record step response ----
  for (int i = 0; i < STEP_SAMPLES; ++i) {
    tick += SAMPLE_PERIOD_US;
    waitUntilUs(tick);
    uint32_t now = micros();
    g_stepVel[i] = readVelocityCountsPerSec(now);
  }
  stopMotor();

  // ---- 4. Final value ----
  float finalSum = 0.0f;
  for (int i = STEP_SAMPLES - FINAL_AVG_SAMPLES; i < STEP_SAMPLES; ++i) {
    finalSum += g_stepVel[i];
  }
  float finalVel = finalSum / FINAL_AVG_SAMPLES;

  float prevSum = 0.0f;
  for (int i = STEP_SAMPLES - 2 * FINAL_AVG_SAMPLES;
       i < STEP_SAMPLES - FINAL_AVG_SAMPLES; ++i) {
    prevSum += g_stepVel[i];
  }
  float prevVel = prevSum / FINAL_AVG_SAMPLES;

  float stepRaw = finalVel - baseline;
  float sign = (stepRaw >= 0.0f) ? 1.0f : -1.0f;
  float stepAmp = fabsf(stepRaw);

  Serial.println();
  Serial.println(F("=== Motor Step Response / Bandwidth Estimate ==="));
  Serial.print(F("Sampling: "));
  Serial.print(1000000.0f / SAMPLE_PERIOD_US, 1);
  Serial.print(F(" Hz (Ts = "));
  Serial.print(dtMs, 2);
  Serial.println(F(" ms)"));

  if (stepAmp < fmaxf(5.0f * noiseStd, 1.0f)) {
    Serial.println(F("ERROR: Step response too small or noisy."));
    Serial.println(F("Check motor wiring, encoder, STEP_DUTY and load."));
    return;
  }

  // ---- 5. Extract step-response features ----
  float tOnset = findCrossingMs(g_stepVel, STEP_SAMPLES, baseline, sign,
                                fmaxf(0.02f * stepAmp, 5.0f * noiseStd), dtMs);
  float t10 = findCrossingMs(g_stepVel, STEP_SAMPLES, baseline, sign,
                             0.10f * stepAmp, dtMs);
  float t63 = findCrossingMs(g_stepVel, STEP_SAMPLES, baseline, sign,
                             0.632f * stepAmp, dtMs);
  float t90 = findCrossingMs(g_stepVel, STEP_SAMPLES, baseline, sign,
                             0.90f * stepAmp, dtMs);

  if (isnan(t10) || isnan(t63) || isnan(t90)) {
    Serial.println(F("ERROR: Response did not reach 10% / 63.2% / 90%."));
    Serial.println(F("Increase STEP_DURATION_MS or STEP_DUTY (safely)."));
    return;
  }

  float trMs = t90 - t10;

  // First-order estimates
  float tauMs = (t63 - t10) / 0.89464f;  // t63 - t10 = 0.8946 * tau
  float tauRiseMs = trMs / 2.1972f;      // t_r = 2.197 * tau

  float fBwTauHz = 1.0f / (2.0f * PI * (tauMs / 1000.0f));
  float fBwRiseHz = 0.35f / (trMs / 1000.0f);
  float fBwHz = 0.5f * (fBwTauHz + fBwRiseHz);

  Serial.print(F("Baseline noise (std): "));
  Serial.print(noiseStd, 2);
  Serial.println(F(" counts/s"));
  Serial.print(F("Final speed: "));
  Serial.print(finalVel, 2);
  Serial.println(F(" counts/s"));
  Serial.print(F("Response onset (approx dead time): "));
  if (isnan(tOnset)) {
    Serial.println(F("n/a"));
  } else {
    Serial.print(tOnset, 2);
    Serial.println(F(" ms"));
  }

  Serial.print(F("t10 = "));
  Serial.print(t10, 2);
  Serial.print(F(" ms, t63 = "));
  Serial.print(t63, 2);
  Serial.print(F(" ms, t90 = "));
  Serial.print(t90, 2);
  Serial.println(F(" ms"));

  Serial.print(F("Rise time t_r (10-90%) = "));
  Serial.print(trMs, 2);
  Serial.println(F(" ms"));
  Serial.print(F("tau (from t63-t10) = "));
  Serial.print(tauMs, 2);
  Serial.println(F(" ms"));
  Serial.print(F("tau (from rise time) = "));
  Serial.print(tauRiseMs, 2);
  Serial.println(F(" ms"));

  Serial.print(F("f_BW = 1/(2*pi*tau) = "));
  Serial.print(fBwTauHz, 3);
  Serial.println(F(" Hz"));
  Serial.print(F("f_BW = 0.35/t_r = "));
  Serial.print(fBwRiseHz, 3);
  Serial.println(F(" Hz"));
  Serial.print(F("Estimated motor plant bandwidth = "));
  Serial.print(fBwHz, 3);
  Serial.println(F(" Hz"));

  if (fabsf(finalVel - prevVel) > 0.05f * stepAmp) {
    Serial.println(F("WARNING: Response may not have reached steady state."));
    Serial.println(F("Increase STEP_DURATION_MS and repeat the test."));
  }

  if (fabsf(fBwTauHz - fBwRiseHz) > 0.2f * fmaxf(fBwTauHz, fBwRiseHz)) {
    Serial.println(F("WARNING: Estimates differ by >20%."));
    Serial.println(F("Response may not be first-order (delay, current limit,"));
    Serial.println(F("or mechanical resonance). Use sine sweep / SysID."));
  }

  Serial.println(F("NOTE: This is open-loop plant bandwidth."));
  Serial.println(F("Closed-loop bandwidth depends on controller tuning."));

  // ---- 6. Optional CSV for serial plotter / host logging ----
  if (PRINT_STEP_CSV) {
    Serial.println(F("#CSV_START"));
    Serial.println(F("t_ms,vel_counts_per_s"));
    for (int i = 0; i < STEP_SAMPLES; ++i) {
      float tMs = ((float)i + 0.5f) * dtMs;
      Serial.print(tMs, 2);
      Serial.print(',');
      Serial.println(g_stepVel[i], 2);
    }
    Serial.println(F("#CSV_END"));
  }
}

// ======================= Arduino entry points =======================

void setup() {
  Serial.begin(115200);
  delay(500);

  pinMode(PIN_MOTOR_PWM, OUTPUT);
  pinMode(PIN_MOTOR_IN1, OUTPUT);
  pinMode(PIN_MOTOR_IN2, OUTPUT);
  pinMode(PIN_ENCODER_A, INPUT_PULLUP);
  pinMode(PIN_ENCODER_B, INPUT_PULLUP);
  stopMotor();

  attachInterrupt(digitalPinToInterrupt(PIN_ENCODER_A), encoderISR, CHANGE);

  Serial.println(F("Motor BW step test ready."));
  Serial.println(F("Send any character to run the test."));

  runStepTest();
}

void loop() {
  if (Serial.available()) {
    while (Serial.available()) Serial.read();
    runStepTest();
  }
}

/*
 * SPDX-FileCopyrightText: The LineageOS Project
 * SPDX-License-Identifier: Apache-2.0
 */

#pragma once

#include <cstdint>

namespace aidl {
namespace android {
namespace hardware {
namespace vibrator {

/*
 * The motor of the Lumia 950, as its motion sensor feels it with the phone on a
 * table. Strengths go up to 1, the peak acceleration at full speed. The kernel has
 * the voltages and the times of the same motor in the device tree.
 */
struct Point {
    float strength;
    float value;
};

/* How long the motor is driven for a pulse, in ms */
constexpr Point kPulseMs[] = {
        {0.00f, 0},  {0.05f, 16}, {0.09f, 20}, {0.14f, 24}, {0.24f, 28}, {0.32f, 32},
        {0.39f, 36}, {0.50f, 40}, {0.64f, 45}, {0.86f, 50}, {1.00f, 56},
};
/* The magnitude the driver wants for a steady vibration */
constexpr Point kMagnitude[] = {
        {0.25f, 0.0f}, {0.34f, 0.2f}, {0.42f, 0.4f}, {0.65f, 0.6f}, {0.83f, 0.8f}, {1.00f, 1.0f},
};

/* The driver brakes the motor for as long after each pulse */
constexpr int32_t kBrakeMs = 29;
/* Vibrations shorter than this never reach the speed they ask for: they are pulses */
constexpr int32_t kShortMs = 56;
/* What the motor needs before it is felt at all, added to the pulses asked by length */
constexpr int32_t kLeadMs = 12;

}  // namespace vibrator
}  // namespace hardware
}  // namespace android
}  // namespace aidl

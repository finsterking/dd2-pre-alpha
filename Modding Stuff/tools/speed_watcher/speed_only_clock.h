#pragma once

#include <array>
#include <cstdint>

namespace dd2speed {

constexpr std::uint32_t kScaleUnit = 1000;
constexpr std::array<std::uint32_t, 4> kSpeedSteps = {1000, 2000, 4000, 5000};

struct ClockState {
    std::uint64_t last_real = 0;
    std::uint64_t virtual_time = 0;
};

inline std::uint64_t advance_clock(ClockState &state, std::uint64_t real,
                                   std::uint32_t scale) {
    if (state.last_real == 0) {
        state.last_real = real;
        state.virtual_time = real;
        return state.virtual_time;
    }
    const std::uint64_t delta = real > state.last_real ? real - state.last_real : 0;
    state.last_real = real;
    state.virtual_time += delta * scale / kScaleUnit;
    return state.virtual_time;
}

inline std::uint32_t next_speed_step(std::uint32_t current) {
    for (std::size_t index = 0; index < kSpeedSteps.size(); ++index)
        if (kSpeedSteps[index] == current)
            return kSpeedSteps[(index + 1) % kSpeedSteps.size()];
    return kSpeedSteps[0];
}

} // namespace dd2speed

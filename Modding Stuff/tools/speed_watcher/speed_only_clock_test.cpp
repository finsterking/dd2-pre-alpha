#include "speed_only_clock.h"

#include <cstdint>
#include <iostream>

namespace {

int failures = 0;

void expect(std::uint64_t actual, std::uint64_t wanted, const char *label) {
    if (actual != wanted) {
        std::cerr << label << ": got " << actual << ", wanted " << wanted << '\n';
        ++failures;
    }
}

} // namespace

int main() {
    using dd2speed::ClockState;
    using dd2speed::advance_clock;
    using dd2speed::next_speed_step;

    ClockState clock;
    expect(advance_clock(clock, 1000, 1000), 1000, "first read seeds real time");
    expect(advance_clock(clock, 1100, 2000), 1200, "2x scales only the new delta");
    expect(advance_clock(clock, 1200, 5000), 1700, "speed change stays continuous");
    expect(advance_clock(clock, 1150, 5000), 1700, "backward real clock cannot reverse");
    expect(advance_clock(clock, 1250, 1000), 1800, "recovery uses last observed real clock");

    expect(next_speed_step(1000), 2000, "1x to 2x");
    expect(next_speed_step(2000), 4000, "2x to 4x");
    expect(next_speed_step(4000), 5000, "4x to 5x");
    expect(next_speed_step(5000), 1000, "5x wraps to 1x");
    expect(next_speed_step(3000), 1000, "unknown scale recovers to 1x");

    if (failures != 0)
        return 1;
    std::cout << "speed-only clock: continuity, monotonicity, scaling and cycle verified\n";
    return 0;
}

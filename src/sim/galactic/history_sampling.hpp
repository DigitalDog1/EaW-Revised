#pragma once

#include "eawr/sim/galactic/types.hpp"

#include <cstdint>
#include <span>

namespace eawr::sim::galactic::detail {
// GREF-24/25: input preparation and archive insertion follow the same clock.
[[nodiscard]] constexpr bool history_sample_due(std::uint64_t tick) noexcept {
    return tick < 3 || tick % 30 == 0;
}

template<class Source>
[[nodiscard]] std::span<const CensusObject> history_actors(bool sampling, const Source& source) {
    return sampling ? source.actor_inputs() : std::span<const CensusObject>{};
}
} // namespace eawr::sim::galactic::detail

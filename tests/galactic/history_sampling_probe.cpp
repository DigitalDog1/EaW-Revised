#include "../../src/sim/galactic/history_sampling.hpp"
#include "eawr/sim/galactic/history.hpp"

#include <iostream>
#include <string>

namespace gc = eawr::sim::galactic;

struct CountedSource {
    gc::CensusObject record{};
    mutable int calls{};

    std::span<const gc::CensusObject> actor_inputs() const {
        ++calls;
        return {&record, 1};
    }
};

int main(int argc, char** argv) {
    if (argc != 3) return 2;
    const auto tick = std::stoull(argv[1]);
    CountedSource source;
    const auto actors = gc::detail::history_actors(gc::detail::history_sample_due(tick), source);
    std::vector<gc::HistorySample> archive;
    gc::HistorySample sample{};
    sample.frame = tick;
    gc::service_history(archive, sample, std::string(argv[2]) == "1");
    std::cout << source.calls << ' ' << actors.size() << ' ' << archive.size();
    if (!archive.empty()) std::cout << ' ' << archive.front().frame;
    std::cout << '\n';
}

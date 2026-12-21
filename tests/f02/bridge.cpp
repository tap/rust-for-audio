// F02 experimental local ABI. See README.md for the caller obligations.
#include <algorithm>
#include <cstddef>
#include <cstdint>
#include <memory>
#include <type_traits>
#include <catenae/gain.h>
#include <catenae/delay.h>

namespace c = catenae;
using Gain = c::gain<float, 1>;
using Delay = c::delay<float, 1, 2>;
using Graph = decltype(Gain{.5f, 0} | Delay{});
static_assert(sizeof(int) == 4 && sizeof(std::size_t) == 8);
static_assert(sizeof(float) == 4 && alignof(float) == 4);
static_assert(Graph::exact_latency == c::ratio{2,1});
static thread_local std::size_t created, destroyed, calls, cleanup_errors;

struct Engine {
    Graph graph = Gain{.5f, 0} | Delay{};
    c::memory_of<Graph> memory{};
    Engine() { graph.reset(memory); ++created; }
    ~Engine() noexcept { ++destroyed; }
};
static_assert(std::is_nothrow_destructible_v<Engine>);

extern "C" {
// Test-only counters, on the calling thread. No pointers cross for reporting.
std::size_t f02_count(int which) noexcept {
    return which == 0 ? created : which == 1 ? destroyed : which == 2 ? calls : cleanup_errors;
}

Engine* f02_create(int fault) noexcept {
    try {
        if (fault == 1) throw 1;
        auto owner = std::make_unique<Engine>();
        if (fault == 2) throw 2;
        return owner.release();
    } catch (...) { return nullptr; }
}

int f02_reset(Engine* engine, int fault) noexcept {
    if (!engine) return 1;
    try {
        engine->graph.reset(engine->memory);
        if (fault) throw 5;
        return 0;
    } catch (...) { return 2; }
}

int f02_process(Engine* engine, const float* input, float* output,
                std::size_t frames, int fault) noexcept {
    ++calls;
    if (!output || frames == 0 || frames > 64) return 1;
    std::fill_n(output, frames, 0.f);
    if (!engine || !input) return 1;
    try {
        auto n = engine->graph.process(engine->memory, c::span<const float>(input, frames),
                                       c::span<float>(output, frames));
        if (!fault && n == frames) return 0;
        throw 3; // test late failure after writing
    } catch (...) {
        std::fill_n(output, frames, 0.f);
        return 2;
    }
}

int f02_destroy(Engine* engine, int fault) noexcept {
    if (!engine) return 1;
    try {
        delete engine;
        if (fault) throw 4; // ancillary cleanup report, ownership already consumed
        return 0;
    } catch (...) { ++cleanup_errors; return 2; }
}
}

#ifdef DIRECT_CONTROL
#include <cassert>
#include <cstdio>
int main() {
    for (float tag : {.5f, -.25f}) {
        Engine e;
        auto step = [&](float input) {
            float out = 1;
            auto n = e.graph.process(e.memory, c::span<const float>(&input, 1),
                                     c::span<float>(&out, 1));
            assert(n == 1);
            return out;
        };
        assert(step(tag) == 0 && step(0) == 0 && step(0) == .5f * tag);
        assert(step(tag) == 0);
        e.graph.reset(e.memory);
        assert(step(0) == 0 && step(0) == 0);
    }
    std::puts("Direct gain and delay controls passed");
}
#endif

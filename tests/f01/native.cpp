// F01. Offline, single-threaded measurements only. No export or foreign API.
#include <algorithm>
#include <array>
#include <cfenv>
#include <cmath>
#include <cstdio>
#include <cstring>
#include <cstdlib>
#include <limits>
#include <type_traits>
#include <vector>
#include <xmmintrin.h>

#include "catenae/dc_blocker.h"
#include "catenae/delay.h"
#include "catenae/fft_fir.h"
#include "catenae/gain.h"
#include "catenae/offset.h"
#include "catenae/oversample.h"
#include "catenae/parallel.h"
#include "catenae/planar_section.h"
#include "catenae/steady.h"

namespace c = catenae;
using Samples = std::vector<float>;
using Counts = std::vector<std::size_t>;
using Gain = c::gain<float, 1>;
using Delay = c::delay<float, 1, 2>;

void require(bool ok, const char* test) {
    if (!ok) {
        std::fprintf(stderr, "F01 failed at %s\n", test);
        std::exit(1);
    }
}

bool matches(const Samples& got, const Samples& want, float tolerance = 0) {
    if (got.size() != want.size()) return false;
    for (std::size_t i = 0; i < got.size(); ++i) {
        if (!(std::abs(got[i] - want[i]) <= tolerance)) return false;
    }
    return true;
}

// Project restrictions for these small, disjoint, single-rate external ports.
// The only bursting configuration writes whole hops of four.
bool valid(std::size_t channels, std::size_t values, const Counts& calls,
           std::size_t output_frames, std::size_t quantum, unsigned half_frame_delay) {
    if ((channels != 1 && channels != 2) || values % channels || values / channels > 128 ||
        half_frame_delay % 2 || (quantum != 1 && quantum != 4)) return false;
    std::size_t left = values / channels;
    std::size_t pending = 0;
    for (auto n : calls) {
        if (n == 0 || n > left) return false;
        left -= n;
        pending += n;
        if (pending / quantum * quantum > output_frames) return false;
        pending %= quantum;
    }
    return !left && values && output_frames >= quantum;
}

struct NoEvents {
    template<class C> void operator()(C&, std::size_t) const {}
};

// Inputs and expected per-call frame counts are specified independently.
template<class C, class Event = NoEvents>
Samples render(C graph, const Samples& input, const Counts& calls, const Counts& written,
               std::size_t zeros, std::size_t drained, Event event = {},
               bool discard_first_piece = false) {
    constexpr std::size_t channels = C::input_port::channels;
    static_assert(channels == C::output_port::channels);
    constexpr std::size_t room = 128;
    // The recursive filter runs alone. It has no exact alignment promise.
    static_assert(!C::has_exact_latency || C::exact_latency.down <= 2);
    constexpr unsigned delay = C::has_exact_latency ? 2 * C::exact_latency.up / C::exact_latency.down : 0;
    require(valid(channels, input.size(), calls, room, C::output_quantum, delay) &&
            written.size() == calls.size(), "input shape");
    for (float x : input) require(std::isfinite(x) && std::abs(x) <= 1, "domain");
    c::memory_of<C> mem{};
    Samples scratch(room * channels);
    Samples trace;
    auto process = [&](const float* x, std::size_t n) {
        return graph.process(mem, c::span<const float>(x, n * channels),
                             c::span<float>(scratch.data(), scratch.size()));
    };

    // Discard a nonzero history in the same storage before the measured run.
    graph.reset(mem);
    Samples dirty(5 * channels, .25f);
    process(dirty.data(), 5);
    graph.reset(mem);
    std::size_t at = 0;
    for (std::size_t i = 0; i < calls.size(); ++i) {
        if (discard_first_piece && i == 1) graph.reset(mem);
        event(graph, at);
        std::fill(scratch.begin(), scratch.end(), NAN);
        const auto n = process(input.data() + at * channels, calls[i]);
        require(n == written[i] && n <= room, "process count");
        trace.insert(trace.end(), scratch.begin(), scratch.begin() + n * channels);
        at += calls[i];
    }
    require(graph.tail_frames() == zeros, "zero padding");
    std::size_t total = 0;
    while (zeros) {
        const std::size_t before = zeros;
        std::fill(scratch.begin(), scratch.end(), NAN);
        const auto n = graph.flush(mem, c::span<float>(scratch.data(), scratch.size()), c::tail::exact);
        zeros = graph.flush_remaining(mem.state, c::tail::exact);
        require(zeros < before && n <= room, "flush progress");
        total += n;
        trace.insert(trace.end(), scratch.begin(), scratch.begin() + n * channels);
    }
    require(total == drained, "flush count");
    return trace;
}

void serial() {
    auto a = (Gain{.5f, 0} | Delay{}) | Gain{.5f, 0};
    auto b = Gain{.5f, 0} | (Delay{} | Gain{.5f, 0});
    static_assert(std::is_same_v<decltype(a), decltype(b)>);
    const auto edit = [](auto& chain, std::size_t frame) {
        if (frame == 3) c::stage<0>(chain).set_design({1.f, 0});
        if (frame == 4) c::stage<0>(chain).set_design({.5f, 2});
    };
    const Samples step(7, .5f);
    const Samples predicted{0, 0, .125f, .125f, .125f, .25f, .1875f, .125f, .125f};
    const Counts p{3, 1, 3}, q{1, 2, 1, 1, 2};
    require(matches(render(a, step, p, p, 2, 2, edit), predicted), "left grouping");
    require(matches(render(b, step, q, q, 2, 2, edit), predicted), "right grouping");
    // 12 kHz at 48 kHz. The two-frame delay reverses phase.
    require(matches(render(a, {0,.5f,0,-.5f,0,.5f,0,-.5f}, {8}, {8}, 2, 2),
                    {0,0,0,.125f,0,-.125f,0,.125f,0,-.125f}), "quarter rate");
}

void routing() {
    const Samples tags{.5f,0, 0,-.25f, 0,0, 0,0, .125f,0, 0,.75f};
    const Counts calls{1, 3, 2};
    c::parallel<Gain, Delay> branches{Gain{.5f,0}, Delay{}};
    static_assert(decltype(branches)::exact_latency.up == 2);
    const Samples expected{0,0, 0,0, .25f,0, 0,-.25f, 0,0, 0,0, .0625f,0, 0,.75f};
    require(matches(render(c::chain{branches}, Samples(12), calls, calls, 2, 2),
                    Samples(16)), "silence after reset");
    auto y = render(c::chain{branches}, tags, calls, calls, 2, 2);
    require(matches(y, expected), "parallel");
    for (std::size_t n = 0; n < y.size(); n += 2) std::swap(y[n], y[n + 1]);
    require(!matches(y, expected), "swapped channels accepted");
    auto section = c::planar<2>(Gain{.5f,0} | Delay{});
    require(matches(render(c::chain{section}, tags, calls, calls, 2, 2),
                    {0,0, 0,0, .25f,0, 0,-.125f, 0,0, 0,0, .0625f,0, 0,.375f}), "planar");
}

// Test-only trace. Never encode the scheduler's decisions in the audio.
struct Pieces {
    std::array<std::size_t, 7> sizes{};
    std::size_t count = 0;
    Counts observed() const { return Counts(sizes.begin(), sizes.begin() + count); }
};

struct Piece : c::one_to_one_immediate {
    using input_port = c::port<float, 1>;
    using output_port = input_port;
    using workspace = c::no_workspace;
    struct state {};
    static constexpr bool rests_at_zero = true;
    static constexpr bool is_in_place = false;
    Pieces* log = nullptr;
    std::size_t run(state&, workspace&, c::span<const float> in, c::span<float> out) const noexcept {
        if (log && in.size()) {
            require(log->count < log->sizes.size(), "piece trace capacity");
            log->sizes[log->count++] = in.size();
        }
        for (std::size_t i = 0; i < in.size(); ++i) out[i] = in[i];
        return in.size();
    }
};
template<> struct catenae::is_stage<Piece> : std::true_type {};

void chunks() {
    const Samples tags{.125f, -.25f, .375f, -.5f, .625f, -.75f, .875f};
    const auto reference = render(c::chain{Piece{}}, tags, {7}, {7}, 0, 0);
    auto identical = [&](const Samples& y) {
        return y.size() == tags.size() &&
               std::memcmp(y.data(), tags.data(), tags.size() * sizeof(float)) == 0;
    };
    require(identical(reference), "default chunk audio");
    auto trial = [&](const Counts& calls, const Counts& expected, const Counts& wrong) {
        Pieces log;
        Piece probe;
        probe.log = &log;
        auto begin = [&](auto&, std::size_t at) { if (!at) log.count = 0; };
        auto y = render(c::with_chunk<4>(probe), tags, calls, calls, 0, 0, begin);
        require(identical(y), "split changed samples");
        require(log.observed() == expected && log.observed() != wrong, "piece schedule");
        std::copy_n(tags.begin(), expected.back(), y.end() - expected.back());
        require(!identical(y), "replayed final piece accepted");
    };
    trial({7}, {4,3}, {2,4,1});
    trial({2,5}, {2,4,1}, {4,3});
}

void bursts() {
    using FIR = c::fft_fir<float, 1, 3, 4>;
    using Design = FIR::design_type;
    Design::table_type spectrum{};
    std::array<c::complex<double>, Design::workspace_size> work{};
    auto taps = Design::taps_type::from_table({.25f, .5f, .25f});
    auto kernel = FIR::from_taps(taps, spectrum, work);
    require(kernel.has_value(), "FIR preparation");
    const Samples x{.5f, 0, -.25f, 0, 0, .75f, 0, 0, .25f};
    const Counts split{3, 1, 2, 3};
    Samples conv{.125f, .25f, .0625f, -.125f, -.0625f, .1875f, .375f, .1875f,
                 .0625f, .125f, .0625f, 0, 0, 0, 0, 0};
    require(matches(render(c::chain{*kernel}, x, split, {0,4,0,4}, 7, 8), conv, 2e-7f), "hop");
    auto graph = c::chain{c::steady{*kernel}};
    static_assert(decltype(graph)::exact_latency.up == 4);
    conv.insert(conv.begin(), 3, 0);
    require(matches(render(graph, x, split, split, 10, 10), conv, 2e-7f), "steady split");
    require(matches(render(graph, x, {9}, {9}, 10, 10), conv, 2e-7f), "steady whole");
    auto lost = render(graph, x, split, split, 10, 10, NoEvents{}, true);
    require(!matches(lost, conv, 2e-7f), "lost residual accepted");
}

// An independent double-precision half-band response. Evaluate only the
// non-trivial phase, using the standard library's modified Bessel function.
std::array<double, 39> half_band() {
    std::array<double, 39> h{};
    constexpr double beta = .1102 * (74 - 8.7);
    double sum = 0;
    for (int i = 0; i <= 38; i += 2) {
        const double u = (i - 19) / 19.;
        const double angle = std::acos(-1.) * (i - 19) / 2;
        h[i] = std::sin(angle) / angle * std::cyl_bessel_i(0., beta * std::sqrt(1 - u * u));
        sum += h[i];
    }
    for (double& tap : h) tap /= sum;
    h[19] = 1;
    return h;
}

void mixed_rate() {
    // Left: half-scale impulse at 0. Right: negative quarter at 1.
    // Filter twice at double rate with four local frames of total delay.
    const auto h = half_band();
    Samples expected(2 * (5 + 41));
    expected[2 * 21] = .5f;
    for (int t = 0; t < 46; ++t) {
        double sum = 0;
        for (int i = 0; i < 39; ++i) {
            int j = 2 * (t - 1) - 4 - i;
            if (0 <= j && j < 39) sum += h[i] * h[j];
        }
        expected[2 * t + 1] = static_cast<float>(-.125 * sum);
    }
    using Wet = c::oversample<2, c::delay<float,1,3>>;
    static_assert(Wet::bare_latency == c::ratio{41, 2});
    static_assert(Wet::delay_frames == 1 && Wet::delay_rate == 2);
    c::parallel<Gain, Wet> pair{Gain{1,0}, Wet{c::delay<float,1,3>{}}};
    static_assert(decltype(pair)::exact_latency == c::ratio{21,1});
    const Samples in{.5f,0, 0,-.25f, 0,0, 0,0, 0,0};
    require(!valid(2, in.size(), {1,2,2}, 128, 1, Wet::bare_latency.up),
            "fractional alignment accepted");
    auto y = render(c::chain{pair}, in, {1,2,2}, {1,2,2}, 41, 41);
    auto aligned = [&] {
        if (y.size() != expected.size()) return false;
        for (std::size_t i = 0; i < y.size(); i += 2) {
            if (y[i] != expected[i] || !(std::abs(y[i+1] - expected[i+1]) <= 2e-7f))
                return false;
        }
        return true;
    };
    require(aligned(), "mixed rate");
    y[42] = std::nextafter(.5f, 0.f);
    require(!aligned(), "dry amplitude drift accepted");
    y[42] = .5f;
    for (std::size_t i = y.size() - 1; i >= 3; i -= 2) y[i] = y[i - 2];
    require(!aligned(), "misalignment accepted");
}

void feedback() {
    constexpr double p = .999;
    Samples expected(4 + 13809);
    for (int i = 0; i < 4; ++i) expected[i] = .25 * .9995 * std::pow(p, i);
    for (int i = 0; i < 13809; ++i)
        expected[4 + i] = .25 * .9995 * (std::pow(p, 4) - 1) * std::pow(p, i);
    auto y = render(c::chain{c::dc_blocker<float,1>{}}, Samples(4, .25f), {1,3}, {1,3}, 13809, 13809);
    require(matches(y, expected, 5e-7f) && std::abs(y.back()) < 1e-6f, "feedback decay");
}

extern "C" __attribute__((noinline)) float strict_site(float a, float b) {
    return a * b - 1.f;
}

void arithmetic() {
    static_assert(std::numeric_limits<float>::is_iec559 && sizeof(float) == 4);
    require(std::fegetround() == FE_TONEAREST && (_mm_getcsr() & 0xe040u) == 0, "floating environment");
    const float a = 1.f + 0x1p-13f, b = 1.f - 0x1p-13f;
    float z = strict_site(a,b);
    require(z == 0 && !std::signbit(z) && std::fma(a,b,-1.f) == -0x1p-26f, "fusion control");
    auto y = render(Gain{a,0} | c::offset<float,1>{-1.f}, {b}, {1}, {1}, 0, 0);
    require(y[0] == 0 && !std::signbit(y[0]), "native rounding");
    y = render(c::chain{Gain{.5f,0}}, {0x1p-126f,-0.f}, {2}, {2}, 0, 0);
    require(y[0] == 0x1p-127f && std::fpclassify(y[0]) == FP_SUBNORMAL &&
            y[1] == 0 && std::signbit(y[1]), "underflow and negative zero");
}

void rejection() {
    require(!valid(2, 3, {1}, 4, 1, 0) && !valid(1, 4, {3,1}, 3, 4, 0) &&
            !valid(1, 4, {3,2}, 4, 1, 0) && !valid(0, 4, {2}, 4, 1, 0), "shape");
    Samples x{NAN, INFINITY, -INFINITY, 1.5f, .5f};
    int bad = 0;
    for (auto& v : x) {
        if (!std::isfinite(v) || std::abs(v) > 1) {
            v = 0;
            ++bad;
        }
    }
    require(bad == 4 && matches(render(c::chain{Delay{}}, x, {5}, {5}, 2, 2),
                                {0,0,0,0,0,0,.5f}), "sanitized continuation");
}

int main() {
    arithmetic();
    rejection();
    serial();
    routing();
    chunks();
    bursts();
    mixed_rate();
    feedback();
    std::puts("F01 local checks passed");
}

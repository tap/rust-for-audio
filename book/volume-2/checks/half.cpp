#include "half.hpp"
#include <limits>
// ANCHOR: native
static_assert(sizeof(float) == 4 && std::numeric_limits<float>::is_iec559);
static_assert(sizeof(int) == 4 && sizeof(std::size_t) == 8);
extern "C" int half_block(const float* src, float* dst, std::size_t n) noexcept {
    if (!src || !dst || !n || n > 64) return 1;
    for (std::size_t i = 0; i < n; ++i) dst[i] = src[i] * 0.5f;
    return 0;
}
// ANCHOR_END: native

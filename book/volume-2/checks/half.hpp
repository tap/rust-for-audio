#pragma once
#include <cstddef>
// ANCHOR: declaration
extern "C" int half_block(const float* src, float* dst, std::size_t n) noexcept;
// ANCHOR_END: declaration

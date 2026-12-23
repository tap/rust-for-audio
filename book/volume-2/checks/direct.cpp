#include "half.hpp"
#include <cassert>
// ANCHOR: direct
int main() {
    const float x[2] = {-0.25f, 0.5f};
    float y[2] = {};
    assert(half_block(x, y, 2) == 0);
    assert(y[0] == -0.125f && y[1] == 0.25f);
}
// ANCHOR_END: direct

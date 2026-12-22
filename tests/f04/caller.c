// Only the two fixed, statically linked functions may be dispatched.
#include "entry.h"
#include <cpuid.h>
#include <fenv.h>
#include <float.h>
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <xmmintrin.h>

_Static_assert(sizeof(float) == 4 && FLT_RADIX == 2 && FLT_MANT_DIG == 24 &&
               FLT_MIN_EXP == -125 && FLT_MAX_EXP == 128, "binary32 required");

static void check(int ok, const char *reason) {
    if (!ok) {
        fprintf(stderr, "F04 failure: %s\n", reason);
        exit(1);
    }
}

static uint32_t bits(float value) {
    uint32_t word;
    memcpy(&word, &value, sizeof word);
    return word;
}

static int strict(unsigned csr) {
    const unsigned daz = 1u << 6; // MXCSR denormals-are-zero
    return fegetround() == FE_TONEAREST &&
           !(csr & (_MM_ROUND_MASK | _MM_FLUSH_ZERO_MASK | daz)) &&
           (csr & _MM_MASK_MASK) == _MM_MASK_MASK;
}

enum status { ok, identity, abi, binding, environment };

static enum status invoke(unsigned request, unsigned owner, unsigned version,
                          scalar *entry, float *sample) {
    if (request != owner || (request != 1 && request != 2)) return identity;
    if (version != 1) return abi;
    if (entry != (request == 1 ? gain_first : offset_first)) return binding;
    if (!strict(_mm_getcsr())) return environment;
    *sample = entry(*sample);
    return ok;
}

int main(void) {
    unsigned a, b, c, d;
    const unsigned required = bit_FXSAVE | bit_SSE | bit_SSE2;
    check(__get_cpuid(1, &a, &b, &c, &d) && (d & required) == required, "CPU");
    const unsigned csr = _mm_getcsr();
    check(strict(csr), "initial FP controls");
    check(!strict(csr | _MM_FLUSH_ZERO_MASK) && !strict(csr | (1u << 6)) &&
          !strict(csr | _MM_ROUND_DOWN) && !strict(csr & ~_MM_MASK_INVALID),
          "simulated MXCSR changes");

    float x = 0.5f;
    check(invoke(1, 2, 1, offset_first, &x) == identity, "stale owner");
    check(invoke(3, 3, 1, gain_first, &x) == identity, "unknown request");
    check(invoke(1, 1, 2, gain_first, &x) == abi, "ABI version");
    check(invoke(1, 1, 1, NULL, &x) == binding, "missing entry");
    check(invoke(1, 1, 1, offset_first, &x) == binding, "swapped entry");
    fenv_t saved;
    check(fegetenv(&saved) == 0 && fesetround(FE_DOWNWARD) == 0, "rounding change");
    enum status denied = invoke(1, 1, 1, gain_first, &x);
    check(fesetenv(&saved) == 0 && strict(_mm_getcsr()), "restore");
    check(denied == environment && calls[0] == 0 && calls[1] == 0 &&
          bits(x) == 0x3f000000, "rejection side effects");

    check(invoke(1, 1, 1, gain_first, &x) == ok && bits(x) == 0x3ec00000 &&
          calls[0] == 1 && calls[1] == 0, "gain then offset");
    float y = 0.5f;
    check(invoke(2, 2, 1, offset_first, &y) == ok && bits(y) == 0x3ea00000 &&
          calls[0] == 1 && calls[1] == 1, "offset then gain");

    const float high = 1.0f + 0x1p-13f, low = 1.0f - 0x1p-13f;
    float separate = product_delta(high, low);
    float fused = fmaf(high, low, -1.0f); // deliberate contrast, outside both entries
    check(bits(separate) == 0 && bits(fused) == 0xb2800000, "contraction");
    check(bits(halve(FLT_MIN)) == 0x00400000 &&
          bits(halve(0x1p-127f)) == 0x00200000 &&
          bits(halve(-0.0f)) == 0x80000000, "subnormal or signed zero");
    check(strict(_mm_getcsr()), "final FP controls");
    printf("MXCSR=%08x static entries=%08x,%08x separate=%08x fused=%08x\n",
           csr, bits(x), bits(y), bits(separate), bits(fused));
}

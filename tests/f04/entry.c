#include "entry.h"

unsigned calls[2];

float gain_first(float x) {
    ++calls[0];
    return x * 0.5f + 0.125f;
}

float offset_first(float x) {
    ++calls[1];
    return (x + 0.125f) * 0.5f;
}

float halve(float x) { return x * 0.5f; }

float product_delta(float a, float b) { return a * b - 1.0f; }

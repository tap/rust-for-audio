// Internal contract for a single-threaded, statically linked C17 fixture.
typedef float scalar(float);
extern scalar gain_first, offset_first, halve;
extern unsigned calls[2];
float product_delta(float a, float b);

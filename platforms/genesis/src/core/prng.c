#include "prng.h"

void core_prng_seed(uint32_t *state, uint32_t seed)
{
    *state = seed;
}

uint32_t core_prng_next(uint32_t *state)
{
    *state = (*state * 1664525u) + 1013904223u;
    return *state;
}

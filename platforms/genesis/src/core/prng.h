#ifndef AYTHER_CORE_PRNG_H
#define AYTHER_CORE_PRNG_H

#include <stdint.h>

/* Initialize PRNG state with a 32-bit seed. */
void core_prng_seed(uint32_t *state, uint32_t seed);

/* Advance PRNG and return the next 32-bit pseudo-random value. */
uint32_t core_prng_next(uint32_t *state);

#endif

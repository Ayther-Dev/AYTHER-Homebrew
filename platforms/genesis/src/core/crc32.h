#ifndef AYTHER_CORE_CRC32_H
#define AYTHER_CORE_CRC32_H

#include <stdint.h>

/* Compute standard IEEE 802.3 CRC-32 (polynomial 0xEDB88320). */
uint32_t core_crc32(const uint8_t *data, uint32_t len);

#endif

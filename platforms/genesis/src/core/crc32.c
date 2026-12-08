#include "crc32.h"

uint32_t core_crc32(const uint8_t *data, uint32_t len)
{
    uint32_t crc = 0xFFFFFFFFu;

    if (!data && len > 0u)
    {
        return 0u;
    }

    for (uint32_t i = 0u; i < len; i++)
    {
        crc ^= (uint32_t)data[i];
        for (uint8_t b = 0u; b < 8u; b++)
        {
            uint32_t mask = (uint32_t)(-(int32_t)(crc & 1u));
            crc = (crc >> 1u) ^ (0xEDB88320u & mask);
        }
    }

    return ~crc;
}

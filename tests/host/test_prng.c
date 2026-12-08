#include "unity.h"
#include "prng.h"

void setUp(void) {}
void tearDown(void) {}

/* T-0.41: Golden 1000-value sequence for seed 0x00C0FFEE. */
void test_prng_golden_sequence_00c0ffee(void)
{
    uint32_t state;
    uint32_t xor_all = 0;
    uint32_t v = 0;

    core_prng_seed(&state, 0x00C0FFEEu);

    for (int i = 1; i <= 1000; i++)
    {
        v = core_prng_next(&state);
        xor_all ^= v;

        if (i == 1)
        {
            TEST_ASSERT_EQUAL_HEX32(0x2a72c675u, v);
        }
        else if (i == 2)
        {
            TEST_ASSERT_EQUAL_HEX32(0x80c2a550u, v);
        }
        else if (i == 100)
        {
            TEST_ASSERT_EQUAL_HEX32(0x99c9c3e2u, v);
        }
        else if (i == 500)
        {
            TEST_ASSERT_EQUAL_HEX32(0xacd5dc32u, v);
        }
        else if (i == 1000)
        {
            TEST_ASSERT_EQUAL_HEX32(0x8b0ca9b6u, v);
        }
    }

    TEST_ASSERT_EQUAL_HEX32(0xf0febe30u, xor_all);
}

int main(void)
{
    UNITY_BEGIN();
    RUN_TEST(test_prng_golden_sequence_00c0ffee);
    return UNITY_END();
}

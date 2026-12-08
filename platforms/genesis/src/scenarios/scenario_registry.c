#include "scenario.h"

extern const ScenarioDesc scn_vid01;
extern const ScenarioDesc scn_vid02;
extern const ScenarioDesc scn_vid03;
extern const ScenarioDesc scn_vid04;
extern const ScenarioDesc scn_vid05;
extern const ScenarioDesc scn_vid06;
extern const ScenarioDesc scn_vid07;
extern const ScenarioDesc scn_vid08;
extern const ScenarioDesc scn_vid09;
extern const ScenarioDesc scn_vid10;
extern const ScenarioDesc scn_vid11;
extern const ScenarioDesc scn_aud01;
extern const ScenarioDesc scn_aud02;
extern const ScenarioDesc scn_aud03;
extern const ScenarioDesc scn_aud04;
extern const ScenarioDesc scn_aud05;
extern const ScenarioDesc scn_aud06;
extern const ScenarioDesc scn_aud07;
extern const ScenarioDesc scn_aud08;
extern const ScenarioDesc scn_aud09;
extern const ScenarioDesc scn_sys01;
extern const ScenarioDesc scn_sys02;
extern const ScenarioDesc scn_sys03;
extern const ScenarioDesc scn_sys04;
extern const ScenarioDesc scn_sys05;
extern const ScenarioDesc scn_sys06;
extern const ScenarioDesc scn_sys07;
extern const ScenarioDesc scn_sys08;
extern const ScenarioDesc scn_demo01;
extern const ScenarioDesc scn_demo02;

const ScenarioDesc *scenario_registry_get(u16 *count)
{
    static ScenarioDesc registry[30];
    static u8 initialized = 0u;

    if (initialized == 0u)
    {
        registry[0] = scn_vid01;
        registry[1] = scn_vid02;
        registry[2] = scn_vid03;
        registry[3] = scn_vid04;
        registry[4] = scn_vid05;
        registry[5] = scn_vid06;
        registry[6] = scn_vid07;
        registry[7] = scn_vid08;
        registry[8] = scn_vid09;
        registry[9] = scn_vid10;
        registry[10] = scn_vid11;
        registry[11] = scn_aud01;
        registry[12] = scn_aud02;
        registry[13] = scn_aud03;
        registry[14] = scn_aud04;
        registry[15] = scn_aud05;
        registry[16] = scn_aud06;
        registry[17] = scn_aud07;
        registry[18] = scn_aud08;
        registry[19] = scn_aud09;
        registry[20] = scn_sys01;
        registry[21] = scn_sys02;
        registry[22] = scn_sys03;
        registry[23] = scn_sys04;
        registry[24] = scn_sys05;
        registry[25] = scn_sys06;
        registry[26] = scn_sys07;
        registry[27] = scn_sys08;
        registry[28] = scn_demo01;
        registry[29] = scn_demo02;
        initialized = 1u;
    }

    *count = 30u;
    return registry;
}

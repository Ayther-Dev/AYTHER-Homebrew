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

const ScenarioDesc *scenario_registry_get(u16 *count)
{
    static ScenarioDesc registry[20];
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
        initialized = 1u;
    }

    *count = 20u;
    return registry;
}

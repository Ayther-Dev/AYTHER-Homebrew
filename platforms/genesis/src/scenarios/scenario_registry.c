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

const ScenarioDesc *scenario_registry_get(u16 *count)
{
    static ScenarioDesc registry[11];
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
        initialized = 1u;
    }

    *count = 11u;
    return registry;
}

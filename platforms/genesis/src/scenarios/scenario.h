#ifndef AYTHER_SCENARIO_H
#define AYTHER_SCENARIO_H

#include <types.h>
#include "../app/text_table.h"
#include "../core/input.h"
#include "../platform/platform.h"

typedef enum
{
    SCN_SEC_DEMO = 0,
    SCN_SEC_VIDEO = 1,
    SCN_SEC_AUDIO = 2,
    SCN_SEC_SYSTEM = 3
} ScenarioSection;

typedef struct
{
    const char *id_str;
    u8 scenario_id;
    TextId name_key;
    ScenarioSection section;
    u8 manual_allowed;
    u8 is_demo;
    u32 seed;
    const AutoSeqSegment *auto_seq;
    u16 auto_seq_count;
    u32 auto_duration_frames;
    void (*open)(u32 seed);
    void (*step)(const CoreInputState *input, u32 game_frame);
    void (*draw)(void);
    void (*close)(void);
} ScenarioDesc;

/* Return pointer to registered scenarios and count. */
const ScenarioDesc *scenario_registry_get(u16 *count);

#endif

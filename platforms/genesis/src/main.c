#include <genesis.h>
#include "../../../third_party/echo/c/echo.h"
#include "app/app.h"
#include "platform/platform.h"

#ifndef BUILD_ID
#define BUILD_ID "00000000"
#endif

__attribute__((used)) const char ayther_build_id[9] = BUILD_ID;

static const void *const empty_instruments[] = {NULL};

int main(bool hardReset)
{
    (void)hardReset;

    VDP_setScreenWidth320();
    VDP_setScreenHeight224();
    VDP_setBackgroundColor(0);

    echo_init(empty_instruments);
    platform_init();
    app_init();
    platform_wait_vblank(0u);

    while (TRUE)
    {
        app_step();
        platform_wait_vblank(1u);
    }

    return 0;
}

#include "genesis.h"

__attribute__((externally_visible))
const ROMHeader rom_header = {
    "SEGA MEGA DRIVE ",
    "(C)AYTHER 2026  ",
    "AYTHER HOMEBREW                                 ",
    "AYTHER HOMEBREW                                 ",
    "GM AYHB0010-00",
    0x0000,
    "JD              ",
    0x00000000,
    0x000FFFFF,
    0xE0FF0000,
    0xE0FFFFFF,
    "RA",
    0xF820,
    0x00200000,
    0x0020FFFF,
    "            ",
    "AYTHER REFERENCE ROM                    ",
    "JUE             "
};

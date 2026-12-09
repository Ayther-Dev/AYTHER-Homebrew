GDK ?= /opt/sgdk
include $(GDK)/common.mk

BUILD_ID ?= $(shell git rev-parse --short=8 HEAD 2>/dev/null || echo 00000000)

SRC := src
RES := res
INC := inc
OUT := out
LINK_SCRIPT := link/md.ld

SRC_C := $(wildcard $(SRC)/*.c) \
         $(wildcard $(SRC)/*/*.c) \
         $(wildcard $(SRC)/*/*/*.c)
SRC_C := $(filter-out $(SRC)/boot/rom_head.c,$(SRC_C))

RES_RES := $(wildcard $(RES)/*.res)
RES_RS  := $(RES_RES:.res=.rs)
RES_H   := $(RES_RES:.res=.h)
RES_DEP := $(RES_RES:.res=.d)

OBJ := $(RES_RES:.res=.o) $(SRC_C:.c=.o)
OBJS := $(addprefix $(OUT)/,$(OBJ))

INCS := -I. -I$(INC) -I$(SRC) -I$(RES) -I$(INCLUDE_LIB) -I$(RES_LIB)
CFLAGS := -O2 -Wall -Wextra -Werror -Werror=date-time \
          -Wno-shift-negative-value -Wno-main -Wno-unused-parameter \
          -fno-builtin -ffunction-sections -fdata-sections -fms-extensions \
          -ffile-prefix-map=$(CURDIR)=. -DBUILD_ID=\"$(BUILD_ID)\" \
          -DSGDK_GCC -m68000 $(INCS) -B$(BIN)

.PHONY: all release clean

all: release

release: $(OUT)/ayther-homebrew.bin $(OUT)/symbol.txt
	$(SIZEBND) $(OUT)/ayther-homebrew.bin -sizealign 131072
	python3 ../../tools/check_rom_header.py --fix --rom $(OUT)/ayther-homebrew.bin

$(OUT)/ayther-homebrew.bin: $(OUT)/rom.out
	$(OBJCPY) -O binary $(OUT)/rom.out $(OUT)/ayther-homebrew.bin

$(OUT)/symbol.txt: $(OUT)/rom.out
	$(NM) -n -l $(OUT)/rom.out > $(OUT)/symbol.txt

$(OUT)/rom.out: $(OUT)/sega.o $(OBJS) $(LINK_SCRIPT)
	$(MKDIR) -p $(dir $@)
	$(ECHO) "$(OBJS)" > $(OUT)/cmd_
	$(CC) -m68000 -B$(BIN) -n -T $(LINK_SCRIPT) -nostdlib \
		$(OUT)/sega.o @$(OUT)/cmd_ $(LIB)/libmd.a $(LIBGCC) \
		-o $(OUT)/rom.out -Wl,--gc-sections
	$(RM) -f $(OUT)/cmd_

$(OUT)/sega.o: $(SRC)/boot/sega.s $(OUT)/rom_head.bin
	$(MKDIR) -p $(dir $@)
	$(CC) -x assembler-with-cpp -Wa,--register-prefix-optional,--bitwise-or \
		$(CFLAGS) -c $(SRC)/boot/sega.s -o $@

$(OUT)/rom_head.bin: $(OUT)/rom_head.o
	$(OBJCPY) -O binary $< $@

$(OUT)/rom_head.o: $(SRC)/boot/rom_head.c
	$(MKDIR) -p $(dir $@)
	$(CC) $(CFLAGS) -c $< -o $@

$(SRC)/boot/sega.s: | $(SRC_LIB)/boot/sega.s
	$(MKDIR) -p $(dir $@)
	$(CP) $| $@

$(SRC)/boot/rom_head.c: | $(SRC_LIB)/boot/rom_head.c
	$(MKDIR) -p $(dir $@)
	$(CP) $| $@

$(OUT)/%.o: %.c
	$(MKDIR) -p $(dir $@)
	$(CC) $(CFLAGS) -MMD -c $< -o $@

$(OUT)/%.o: %.rs
	$(MKDIR) -p $(dir $@)
	$(CC) -x assembler-with-cpp -Wa,--register-prefix-optional,--bitwise-or \
		$(CFLAGS) -c $< -o $@

%.rs: %.res
	$(RESCOMP) $< $@

clean:
	$(RM) -rf $(OUT) $(RES_RS) $(RES_H) $(RES_DEP)

# Builds the step 2 test program. Needs the amiga-debug extension for VS Code, opened once so its tools are ready to run.
# make            umbrage-step2.adf, and build/a.exe and build/debug.adf to start it from VS Code
TOOLS ?= $(lastword $(sort $(wildcard $(HOME)/.vscode/extensions/bartmanabyss.amiga-debug-*/bin/linux)))
B := build
CC := $(TOOLS)/opt/bin/m68k-amiga-elf-gcc
LOADER := ../loader
SOUND := ../sound
OBJ := $(addprefix $(B)/,main.o fast.o disk.o unsound.o c_support.o a_support.o)
EXTRA ?=
# LEAN makes the program 17 KB smaller, and no slower: without it GCC copies code around to save jumps, which cost a 68000 next to nothing
LEAN := -freorder-blocks-algorithm=simple -fno-tree-pre -fno-tree-dominator-opts
FLAGS := $(EXTRA) -g -m68000 -O2 $(LEAN) -nostdlib -Wall -Wextra -Wno-unused-function -Wno-array-bounds -Wno-misleading-indentation -Wno-volatile-register-var --param=min-pagesize=0 -fomit-frame-pointer -fno-tree-loop-distribution -ffunction-sections -fdata-sections -Isrc -I$(B)
export PATH := $(TOOLS)/opt/bin:$(PATH)

all: umbrage-step2.adf $(B)/a.exe
umbrage-step2.adf: $(B)/boot.bin $(B)/disk.bin $(B)/stage.h tools/disk.py
	python3 tools/disk.py $(B) $@
# the program as it is on the disk, and as a file for VS Code to start. They are the same apart from where they go in memory
$(B)/disk.bin: src/link.ld $(B)/start.o $(OBJ)
	$(CC) $(FLAGS) -Wl,--gc-sections,--no-warn-rwx-segments,-T,$^ -o $(B)/disk.elf
	python3 $(LOADER)/check.py $(B)/disk.elf
	python3 tools/flat.py $(B)/disk.elf $@
$(B)/boot.bin: src/boot.s $(B)/disk.bin
	$(CC) $(FLAGS) -Wa,--defsym,SIZE=$$(stat -c %s $(B)/disk.bin) -c $< -o $(B)/boot.o
	$(CC) $(FLAGS) -Wl,-Ttext=0,-e,0 -Wl,--oformat=binary $(B)/boot.o -o $@
$(B)/a.exe: $(B)/a.elf
	$(TOOLS)/elf2hunk $< $@
$(B)/a.elf: $(OBJ)
	$(CC) $(FLAGS) -Wl,--emit-relocs,--gc-sections,-Ttext=0,-Map=$(B)/a.map $^ -o $@
$(B)/main.o: src/main.c src/control.h src/beast.h src/brother.h src/music.h src/voices.h src/sections.h src/breeze.h src/pips.h src/sky.h src/rules.h src/impact.h src/journey.h src/bot.h src/tower.h src/village.h src/siege.h src/load.h src/title.h $(LOADER)/src/disk.h $(LOADER)/src/art.h $(SOUND)/src/unsound.h $(B)/assets.h $(B)/tunes.h $(B)/effects.h $(B)/stage.h
	$(CC) $(FLAGS) -c $< -o $@
$(B)/fast.o: src/fast.s
	$(CC) $(FLAGS) -c $< -o $@
$(B)/disk.o $(B)/start.o: $(B)/%.o: $(LOADER)/src/%.s
	$(CC) $(FLAGS) -c $< -o $@
$(B)/unsound.o: $(SOUND)/src/unsound.s
	$(CC) $(FLAGS) -c $< -o $@
$(B)/c_support.o: src/support/gcc8_c_support.c src/support/gcc8_c_support.h
	$(CC) $(FLAGS) -c $< -o $@
$(B)/a_support.o: src/support/gcc8_a_support.s
	$(CC) $(FLAGS) -Wa,--register-prefix-optional -c $< -o $@
$(B)/assets.h: $(B)/zx5 tools/convert.py tools/order.py tools/accents.py tools/hints.py $(wildcard ../../art/placeholder/*.py ../../art/beast/*.py ../../art/brother/*.py) $(wildcard ../../art/heroine/*.py) ../../art/forest/forest.py ../../art/title/title.png $(wildcard ../../art/village/*.py) ../../art/village/crossing.png ../../art/village/crossing-4.json
	python3 tools/convert.py $(B)
$(B)/tunes.h: $(wildcard ../../music/*.py ../../music/forest/*.py ../../music/village/*.py ../../music/placeholder/*.py)
	python3 ../../music/build.py $(B)
$(B)/effects.h: ../../music/effects/effects.py $(wildcard ../../music/effects/research/*/*.wav)
	python3 ../../music/effects/effects.py $(B)
# packs the art and music. It takes about a minute, but only does what has changed
$(B)/stage.h: tools/stage.py $(SOUND)/sound.py $(B)/zx5 $(B)/assets.h $(B)/tunes.h $(B)/effects.h
	python3 tools/stage.py $(B) $(B)/zx5
$(B)/zx5: $(LOADER)/zx5.c
	gcc -O3 -march=native -o $@ $<
clean:
	rm -rf $(B)
.PHONY: all clean

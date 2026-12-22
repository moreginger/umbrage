# Builds the step 2 test program. Needs the amiga-debug extension for VS Code, opened once so its tools are ready to run.
# make -B FEED=2  the torch flame as sprite 6, fed by the copper
# make            build/a.exe and umbrage-step2.adf
TOOLS ?= $(lastword $(sort $(wildcard $(HOME)/.vscode/extensions/bartmanabyss.amiga-debug-*/bin/linux)))
B := build
CC := $(TOOLS)/opt/bin/m68k-amiga-elf-gcc
FEED ?= 0
FLAGS := -DFEED=$(FEED) -g -m68000 -O2 -nostdlib -Wall -Wextra -Wno-unused-function -Wno-array-bounds -Wno-misleading-indentation -Wno-volatile-register-var -fomit-frame-pointer -fno-tree-loop-distribution -ffunction-sections -fdata-sections -Isrc -I$(B)
export PATH := $(TOOLS)/opt/bin:$(PATH)

umbrage-step2.adf: $(B)/a.exe
	$(TOOLS)/exe2adf -i $< -l "Umbrage step 2" -a $@
$(B)/a.exe: $(B)/a.elf
	$(TOOLS)/elf2hunk $< $@
$(B)/a.elf: $(B)/main.o $(B)/fast.o $(B)/c_support.o $(B)/a_support.o
	$(CC) $(FLAGS) -Wl,--emit-relocs,--gc-sections,-Ttext=0,-Map=$(B)/a.map $^ -o $@
$(B)/main.o: src/main.c src/control.h src/music.h $(B)/assets.h $(B)/forest.h
	$(CC) $(FLAGS) -c $< -o $@
$(B)/fast.o: src/fast.s
	$(CC) $(FLAGS) -c $< -o $@
$(B)/c_support.o: src/support/gcc8_c_support.c src/support/gcc8_c_support.h
	$(CC) $(FLAGS) -c $< -o $@
$(B)/a_support.o: src/support/gcc8_a_support.s
	$(CC) $(FLAGS) -Wa,--register-prefix-optional -c $< -o $@
$(B)/assets.h: tools/convert.py $(wildcard ../../art/placeholder/*.py) ../../art/heroine/heroine.py
	python3 tools/convert.py $(B)
$(B)/forest.h: $(wildcard ../../music/forest/*.py ../../music/placeholder/*.py)
	python3 ../../music/forest/forest.py $(B)
clean:
	rm -rf $(B)
.PHONY: clean

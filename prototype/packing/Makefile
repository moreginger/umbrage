# make         packs the art and shows the sizes (a few minutes: the packer is simple, not fast)
# make time KICKSTART=file    unpacks it on an emulated A500, checks every byte and shows the times
export TOOLS ?= $(lastword $(sort $(wildcard $(HOME)/.vscode/extensions/bartmanabyss.amiga-debug-*/bin/linux)))
export KICKSTART
export PATH := $(TOOLS)/opt/bin:$(PATH)
CC := $(TOOLS)/opt/bin/m68k-amiga-elf-gcc
B := build
S := ../step2/src/support
FLAGS := -g -m68000 -O2 -nostdlib -fomit-frame-pointer -fno-tree-loop-distribution -w -I../step2/src -I$(B) -Wa,-I$(B)
ART := hero beast brother tiles back map

sizes: $(foreach n,$(ART),$(B)/$(n).z $(B)/$(n).l4 $(B)/$(n).shr)
	@for n in $(ART); do echo $$n: raw $$(stat -c%s $(B)/$$n.bin), ZX0-style $$(stat -c%s $(B)/$$n.z), LZ4-style $$(stat -c%s $(B)/$$n.l4), Shrinkler $$(stat -c%s $(B)/$$n.shr); done
time: $(B)/a.exe
	bash time.sh
$(B)/expect.json: prepare.py ../step2/build/assets.h
	python3 prepare.py $(B)
$(ART:%=$(B)/%.bin): $(B)/expect.json ;
$(B)/pack: pack.c $(B)/expect.json
	gcc -O3 -march=native -w -o $@ $<
$(B)/%.z: $(B)/%.bin $(B)/pack
	$(B)/pack z $< $@
$(B)/%.l4: $(B)/%.bin $(B)/pack
	$(B)/pack 4 $< $@
$(B)/%.shr: $(B)/%.bin
	$(TOOLS)/Shrinkler -d -p -3 $< $@ > /dev/null
$(B)/a.exe: src/main.c src/unpack.s $(foreach n,hero beast brother tiles back,$(B)/$(n).z) $(foreach n,hero beast brother,$(B)/$(n).l4) $(B)/beast.shr $(B)/tiles.shr
	$(CC) $(FLAGS) -c src/main.c -o $(B)/main.o
	$(CC) $(FLAGS) -c src/unpack.s -o $(B)/unpack.o
	$(CC) $(FLAGS) -c $(S)/gcc8_c_support.c -o $(B)/c_support.o
	$(CC) $(FLAGS) -Wa,--register-prefix-optional -c $(S)/gcc8_a_support.s -o $(B)/a_support.o
	$(CC) $(FLAGS) -Wl,--emit-relocs,-Ttext=0 $(B)/main.o $(B)/unpack.o $(B)/c_support.o $(B)/a_support.o -o $(B)/a.elf
	$(TOOLS)/elf2hunk $(B)/a.elf $@
.PHONY: sizes time
.SECONDARY:

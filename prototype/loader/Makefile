# make         umbrage-loader.adf. Packing takes about five minutes, and only happens when the art changes
# make test KICKSTART=file    runs it on an emulated A500, with a good disk and with pretend faults
export TOOLS ?= $(lastword $(sort $(wildcard $(HOME)/.vscode/extensions/bartmanabyss.amiga-debug-*/bin/linux)))
export KICKSTART
export PATH := $(TOOLS)/opt/bin:$(PATH)
CC := $(TOOLS)/opt/bin/m68k-amiga-elf-gcc
B := build
FLAGS := -m68000 -O2 -nostdlib -ffreestanding -Wall -Wextra -Wno-unused-function -Wno-array-bounds -fomit-frame-pointer -fno-tree-loop-distribution -I../step2/src/support -I$(B)
OBJ := $(B)/start.o $(B)/disk.o $(B)/main.o $(B)/a_support.o

umbrage-loader.adf: disk.py $(B)/boot.bin $(B)/loader.bin $(B)/stage.bin
	python3 disk.py $(B) $@
$(B)/pack: ../packing/pack.c
	mkdir -p $(B)
	gcc -O3 -march=native -w -o $@ $<
$(B)/stage.bin: prepare.py ../packing/prepare.py $(B)/pack
	python3 prepare.py $(B)
$(B)/loader.bin: src/main.c src/disk.h src/art.h src/start.s src/disk.s src/link.ld $(B)/stage.bin
	$(CC) $(FLAGS) -c src/main.c -o $(B)/main.o
	$(CC) $(FLAGS) -c src/start.s -o $(B)/start.o
	$(CC) $(FLAGS) -c src/disk.s -o $(B)/disk.o
	$(CC) $(FLAGS) -w -Wa,--register-prefix-optional -c ../step2/src/support/gcc8_a_support.s -o $(B)/a_support.o
	$(CC) $(FLAGS) -Wl,-T,src/link.ld $(OBJ) -o $(B)/loader.elf
	python3 check.py $(B)/loader.elf
	$(CC) $(FLAGS) -Wl,-T,src/link.ld -Wl,--oformat=binary $(OBJ) -o $@
$(B)/boot.bin: src/boot.s $(B)/loader.bin
	$(CC) $(FLAGS) -c src/boot.s -o $(B)/boot.o
	$(CC) $(FLAGS) -Wl,-Ttext=0 -Wl,--oformat=binary $(B)/boot.o -o $@
test: umbrage-loader.adf
	python3 test.py
.PHONY: test

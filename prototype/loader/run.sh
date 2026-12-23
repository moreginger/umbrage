#!/bin/bash
# run.sh PORT DISK   starts the test disk in the emulator without a window, as fast as this computer can (warp), waiting for a debugger. Needs TOOLS and KICKSTART
HERE=$(cd "$(dirname "$0")" && pwd)
PORT=$1
DISK=$2
mkdir -p "$HERE/build/state$PORT" "$HERE/build/fsuae$PORT"
cd "$TOOLS/fs-uae" || exit 1
export LD_LIBRARY_PATH=. SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy
exec ./fs-uae --amiga_model=A500 --automatic_input_grab=0 --floppy_drive_0="$DISK" --floppy_drive_speed=100 --warp_mode=1 --remote_debugger=20 --remote_debugger_port="$PORT" --remote_debugger_trigger= --ntsc_mode=1 --uae_ntsc=true --chip_memory=512 --slow_memory=512 --base_dir="$HERE/build/fsuae$PORT" --state_dir="$HERE/build/state$PORT" --kickstart_file="$KICKSTART"

#!/bin/bash
# run.sh FOLDER TRIGGER [extra]   starts the emulator without a window, stopped when a.exe starts. Needs KICKSTART
HERE=$(cd "$(dirname "$0")" && pwd)
D=$1
TR=$2
shift 2
mkdir -p "$HERE/build/state" "$HERE/build/fsuae"
cd "$TOOLS/fs-uae" || exit 1
export LD_LIBRARY_PATH=. SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy
exec ./fs-uae --amiga_model=A500 --automatic_input_grab=0 --hard_drive_0="$TOOLS/../dh0" --hard_drive_1="$D" --remote_debugger=20 --remote_debugger_trigger="$TR" --ntsc_mode=1 --uae_ntsc=true --chip_memory=512 --slow_memory=512 --base_dir="$HERE/build/fsuae" --state_dir="$HERE/build/state" --kickstart_file="$KICKSTART" "$@"

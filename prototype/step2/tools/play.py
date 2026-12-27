"""python3 play.py KICKSTART     Builds the disk image if anything has changed, and starts it like a real Amiga 500 would.
F5 in VS Code runs this. The game used to be started as a program instead, but it has grown too big for that."""
import glob, os, subprocess, sys
here = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); rom = sys.argv[1]
if not os.path.isfile(rom): sys.exit(f'No Kickstart 1.3 at "{rom}". Set amiga.rom-paths.A500 in the VS Code settings.')
if subprocess.call(['make', 'umbrage-step2.adf'], cwd=here): sys.exit('The build failed, so the game was not started.')
tools = sorted(glob.glob(os.path.expanduser('~/.vscode/extensions/bartmanabyss.amiga-debug-*/bin/linux')))[-1] + '/fs-uae'
print('Starting the disk. Close the emulator window to stop.', flush=True)
sys.exit(subprocess.call([tools + '/fs-uae', '--amiga_model=A500', '--chip_memory=512', '--slow_memory=512', '--ntsc_mode=1', '--uae_ntsc=true',
    '--automatic_input_grab=0', '--state_dir=' + tools, '--kickstart_file=' + rom, '--floppy_drive_0=' + here + '/umbrage-step2.adf'], cwd=here))

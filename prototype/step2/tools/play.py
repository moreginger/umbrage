"""python3 play.py KICKSTART     Builds the disk image if anything has changed, and starts it like a real Amiga 500 would.
F5 in VS Code runs this. The game used to be started as a program instead, but it has grown too big for that."""
import glob, os, struct, subprocess, sys
here = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); rom = sys.argv[1]
if not os.path.isfile(rom): sys.exit(f'No Kickstart 1.3 at "{rom}". Set amiga.rom-paths.A500 in the VS Code settings.')
if subprocess.call(['make', 'umbrage-step2.adf'], cwd=here): sys.exit('The build failed, so the game was not started.')
tools = sorted(glob.glob(os.path.expanduser('~/.vscode/extensions/bartmanabyss.amiga-debug-*/bin/linux')))[-1] + '/fs-uae'
def corrected():
    """The emulator always shows the part of the screen that suits PAL, as 4 wide to 3 high. For NTSC that is 21% too wide, with a black strip below, and there is no setting for it.
    So build/emulator has a copy of it with one change: the part it shows (x, y, width and height, in high resolution pixels and half lines). This one has the right shape, and the picture in its middle: 233 lines, so the title loses 3 at the top and bottom."""
    b = open(tools + '/fs-uae', 'rb').read(); whole = (754, 576, 754, 576); pal, ntsc = struct.pack('<8i', *whole, 48, 22, 692, 540), struct.pack('<8i', *whole, 30, 9, 724, 466)
    if b.count(pal) != 1: print('This version of the emulator is different, so the picture will be too wide.'); return tools
    to = here + '/build/emulator'; os.makedirs(to, exist_ok=True)
    for n in os.listdir(tools):
        if n != 'fs-uae' and not os.path.lexists(f'{to}/{n}'): os.symlink(f'{tools}/{n}', f'{to}/{n}')
    if os.path.lexists(to + '/fs-uae'): os.remove(to + '/fs-uae')
    open(to + '/fs-uae', 'wb').write(b.replace(pal, ntsc)); os.chmod(to + '/fs-uae', 0o755); return to
print('Starting the disk. Close the emulator window to stop.', flush=True)
sys.exit(subprocess.call([corrected() + '/fs-uae', '--amiga_model=A500', '--chip_memory=512', '--slow_memory=512', '--ntsc_mode=1', '--uae_ntsc=true',
    '--automatic_input_grab=0', '--state_dir=' + tools, '--kickstart_file=' + rom, '--floppy_drive_0=' + here + '/umbrage-step2.adf'], cwd=here))

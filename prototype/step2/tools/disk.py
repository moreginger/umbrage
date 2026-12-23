"""python3 disk.py BUILD FILE.adf     Puts the boot block, the program and the packed stage file on a disk image.
Also makes BUILD/debug.adf, the same without a boot block, for running the program from VS Code."""
import struct, sys
B, adf = sys.argv[1:]; rd = lambda n: open(f'{B}/{n}', 'rb').read(); STAGE = 30*11*512            # the same as STAGE_SECTOR in main.c
boot, prog, stage = rd('boot.bin'), rd('disk.bin'), rd('stage.bin')
assert 0x58000+(len(prog)+511 & ~511) <= 0x7f000, 'the program is too long for where boot.s loads it'
assert len(boot) <= 1024 and 1024+len(prog) <= STAGE and STAGE+len(stage) <= 901120, 'too big for the disk'
boot = bytearray(boot.ljust(1024, b'\0')); struct.pack_into('>I', boot, 4, 0); s = 0
for (v,) in struct.iter_unpack('>I', boot): s += v; s = (s & 0xffffffff)+(s >> 32)
struct.pack_into('>I', boot, 4, ~s & 0xffffffff)
d = bytearray(901120); d[1024:1024+len(prog)] = prog; d[STAGE:STAGE+len(stage)] = stage; open(f'{B}/debug.adf', 'wb').write(d)
d[:1024] = boot; open(adf, 'wb').write(d); print('program', len(prog), 'bytes, stage', len(stage), 'bytes')

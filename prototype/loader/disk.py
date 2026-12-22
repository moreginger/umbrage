"""python3 disk.py OUTDIR FILE.adf     Puts the boot block, the program and the stage file on a disk image."""
import struct, sys
out, adf = sys.argv[1:]; rd = lambda n: open(f'{out}/{n}', 'rb').read(); STAGE = 40*2*11                      # half way in, on a track boundary
boot, prog, stage = rd('boot.bin'), rd('loader.bin'), rd('stage.bin'); assert len(boot) <= 1024 and len(prog) <= 8192, 'the boot block loads 8 KB'
boot = bytearray(boot.ljust(1024, b'\0')); struct.pack_into('>I', boot, 4, 0); s = 0
for (v,) in struct.iter_unpack('>I', boot): s += v; s = (s & 0xffffffff)+(s >> 32)
struct.pack_into('>I', boot, 4, ~s & 0xffffffff)
d = bytearray(901120); d[:1024] = boot; d[1024:1024+len(prog)] = prog; d[STAGE*512:STAGE*512+len(stage)] = stage; open(adf, 'wb').write(d)

"""python3 flat.py IN.elf OUT.bin     Takes the program out of the linked file, just as it goes into memory."""
import struct, sys
d = open(sys.argv[1], 'rb').read(); at, = struct.unpack_from('>I', d, 28); size, n = struct.unpack_from('>2H', d, 42)
load = [h for h in (struct.unpack_from('>8I', d, at+i*size) for i in range(n)) if h[0] == 1 and h[4]]          # type, offset, address, address, bytes in the file, bytes in memory
assert len(load) == 1 and load[0][2] == 0xc00000, 'expected one piece, at the start of the expansion'
open(sys.argv[2], 'wb').write(d[load[0][1]:load[0][1]+load[0][4]])

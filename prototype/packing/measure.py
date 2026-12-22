"""Runs build/run/a.exe on the emulated A500 through its debugger, checks what was unpacked, and prints the times."""
import json, os, re, signal, socket, struct, subprocess, time
HERE = os.path.dirname(os.path.abspath(__file__)); B = HERE+'/build'; PORT = 2872
NAMES = [('heroine, ZX0-style', 'hero'), ('heroine: reorder, mirror, light', 'right'), ('heroine, LZ4-style', 'hero'), ('beast, ZX0-style', 'beast'), ('beast, LZ4-style', 'beast'),
         ('beast, Shrinkler', 'beast'), ('brother, ZX0-style', 'brother'), ('tiles, ZX0-style', 'tiles'), ('tiles, Shrinkler', 'tiles'), ('back layer, ZX0-style', 'back')]

class Debugger:
    def __init__(s):
        s.p = subprocess.Popen([HERE+'/run.sh', B+'/run', ':a.exe', f'--remote_debugger_port={PORT}'], stdout=open(B+'/emulator.log', 'w'), stderr=subprocess.STDOUT, start_new_session=True); s.buf = b''
        for _ in range(100):
            try: s.s = socket.create_connection(('127.0.0.1', PORT), 1); return
            except OSError: time.sleep(.1)
        raise SystemExit('the emulator did not start: see build/emulator.log')
    def send(s, d): s.s.sendall(b'$'+d+b'#%02x' % (sum(d) & 255))
    def reply(s, t=10):
        end = time.time()+t
        while time.time() < end:
            i = s.buf.find(b'$'); j = s.buf.find(b'#', i)
            if i >= 0 and j >= 0 and len(s.buf) >= j+3:
                p = s.buf[i+1:j]; s.buf = s.buf[j+3:]; s.s.sendall(b'+')
                if p[:1] == b'O' and p != b'OK': continue                    # text the program printed
                return p
            s.s.settimeout(max(.01, end-time.time()))
            try: s.buf += s.s.recv(1 << 16)
            except socket.timeout: pass
    def cmd(s, d, t=10): s.send(d); return s.reply(t)

def dump(flag): return subprocess.run(['m68k-amiga-elf-objdump', flag, B+'/a.elf'], capture_output=True, text=True).stdout
heads = dump('-h'); loaded = [m[1] for m in re.finditer(r'^\s*\d+ (\.\S+)\s+(\w+).*\n.*ALLOC', heads, re.M) if int(m[2], 16)]
base = {m[1]: int(m[2], 16) for m in re.finditer(r'^\s*\d+ (\.\S+)\s+\w+\s+(\w+)', heads, re.M)}
sym = re.search(r'^(\w{8}) .{7} (\S+)\s+\w+ res$', dump('-t'), re.M)
want = json.load(open(B+'/expect.json')); e = Debugger()
try:
    e.cmd(b'qSupported:swbreak+'); assert e.cmd(b'?', 60), 'the program did not start'
    ofs = [int(x, 16) for x in e.cmd(b'qOffsets').decode().split(';')]; at = ofs[loaded.index(sym[2])]+int(sym[1], 16)-base[sym[2]]
    for _ in range(60):
        e.send(b'vCont;c'); time.sleep(2); e.s.sendall(b'\x03'); e.reply(5)
        v = struct.unpack('>2H32I', bytes.fromhex(e.cmd(b'm%x,84' % at).decode()))
        if v[0]: break
    assert v[0] and not v[1], 'it did not finish, or ran out of memory'
    for i, (n, k) in enumerate(NAMES): print(f'{n:32} {v[2+i]/715909:6.3f} s  {"every byte right" if v[18+i] == want[k] else "WRONG"}')
    print('heroine facing left:', 'every byte right' if v[33] == want['left'] else 'WRONG')
finally: os.killpg(e.p.pid, signal.SIGTERM)

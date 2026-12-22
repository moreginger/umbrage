"""Runs the test disk on emulated A500s: once as it is, and once with each pretend fault. python3 test.py [port]"""
import os, re, signal, socket, struct, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 2873
NAMES = ('motor and finding track 0', 'heroine unpacked', 'lit pixels unpacked', 'heroine rebuilt', 'everything ready', 'disk finished')
FORM = '>I3H6H2I4H'; FAIL = struct.calcsize('>I3H6H2I')

class Emulator:
    def __init__(s, adf, port):
        s.p = subprocess.Popen([HERE+'/run.sh', str(port), adf], stdout=open(f'{HERE}/build/emulator{port}.log', 'w'), stderr=subprocess.STDOUT, start_new_session=True); s.buf = b''
        for _ in range(100):
            try: s.s = socket.create_connection(('127.0.0.1', port), 1); break
            except OSError: time.sleep(.1)
        else: raise SystemExit('the emulator did not start: see build/emulator.log')
        s.cmd(b'qSupported:swbreak+'); s.cmd(b'?', 25)
    def send(s, d): s.s.sendall(b'$'+d+b'#%02x' % (sum(d) & 255))
    def reply(s, t=10):
        end = time.time()+t
        while time.time() < end:
            i = s.buf.find(b'$'); j = s.buf.find(b'#', i)
            if i >= 0 and j >= 0 and len(s.buf) >= j+3:
                p = s.buf[i+1:j]; s.buf = s.buf[j+3:]; s.s.sendall(b'+')
                if p[:1] == b'O' and p != b'OK': continue
                return p
            s.s.settimeout(max(.01, end-time.time()))
            try: s.buf += s.s.recv(1 << 16)
            except socket.timeout: pass
    def cmd(s, d, t=10): s.send(d); return s.reply(t)
    def read(s, a, n): return bytes.fromhex(s.cmd(b'm%x,%x' % (a, n)).decode())
    def run(s, seconds): s.send(b'vCont;c'); time.sleep(seconds); s.s.sendall(b'\x03'); s.reply(5)
    def close(s): os.killpg(s.p.pid, signal.SIGTERM)

dump = subprocess.run(['m68k-amiga-elf-objdump', '-t', HERE+'/build/loader.elf'], capture_output=True, text=True).stdout
AT = int(re.search(r'^(\w{8}) .* res$', dump, re.M)[1], 16)
def results(e):
    for _ in range(40):
        e.run(1); v = struct.unpack(FORM, e.read(AT, struct.calcsize(FORM)))
        if v[0] == 0x554d4252 and v[1]: return v
    raise SystemExit(f'it never finished: {v}')
def report(name, v):
    print(f'{name}: {"every byte right" if not v[2] else f"{v[2]} parts WRONG"}, {v[10]} tracks read again, {v[11]} times no data')
    print('   '+', '.join(f'{n} {t/1000:.2f} s' for t, n in sorted(zip(v[4:10], NAMES))))
    return not v[2]
CASES = [('good disk', 0, 0, 0), ('a bad track, right on the second try', 83, 1, 0), ('a bad track, right on the sixth try', 84, 5, 0), ('the second-last track bad once', 88, 1, 0), ('no data for two seconds', 0, 0, 2)]
def case(i):
    name, *fault = CASES[i]; d = bytearray(open(HERE+'/umbrage-loader.adf', 'rb').read()); at = 1024+AT-0x60000                 # the faults are settings in the program
    assert d[at:at+4] == b'UMBR'; struct.pack_into('>3H', d, at+FAIL, *fault); adf = f'{HERE}/build/test{i}.adf'; open(adf, 'wb').write(d)
    e = Emulator(adf, PORT+i)
    try: return name, results(e)
    finally: e.close()

if __name__ == '__main__':
    with ThreadPoolExecutor() as pool: ok = [report(*r) for r in pool.map(case, range(len(CASES)))]
    sys.exit(not all(ok))

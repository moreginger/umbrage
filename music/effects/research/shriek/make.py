"""Make the shriek, f.wav, beside this file. Uses ../roar/make.py.

    python3 -I make.py                 from the trimmed clip kept here
    python3 -I make.py FETCHED         cut the clip again first. FETCHED holds the recording, as 263488/263488.wav
"""
import importlib.util, os, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
s = importlib.util.spec_from_file_location('roar', f'{HERE}/../roar/make.py'); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
snarl = m.clip('attack')                  # the recording of the attack roar that was picked
m.HERE = HERE; R = m.R
CLIPS = [('elk', '263488/263488.wav', 1.28, 1.95)]


def cut(root):
    for name, path, start, secs in CLIPS:
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(start), '-t', str(secs), '-i', f'{root}/{path}', '-ac', '1', '-af', 'volume=-5dB', '-ar', str(R),
                        '-c:a', 'pcm_s16le', '-map_metadata', '-1', '-fflags', '+bitexact', f'{HERE}/source-{name}.wav'], check=True)


def f():     # an elk's bugle, far too high for its size, over the attack roar's snarl
    L = 1.6
    v = m.slower(m.clip('elk'), .74); v = m.eq(v, lambda q: m.high(q, 900, 10) * (1 / (1 + (q / 5500) ** 8)))
    v = m.fit(m.even(v, .4), L); g = m.fit(m.slower(snarl, .8), L)
    x = 1.0 * m.shape(m.level(v), (0, .5), (.15, 1), (1.2, 1), (L, 0)) + .8 * m.shape(m.level(g), (0, 0), (.01, 1.2), (.6, .9), (1.1, 0), (L, 0))
    return x, 1.8


if __name__ == '__main__':
    if len(sys.argv) == 2: cut(sys.argv[1])
    m.finish(*f(), 'f')

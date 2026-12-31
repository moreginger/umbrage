"""Makes the music of all the stages, for the game: python3 build.py out-folder

The stages share the hurdy-gurdy, the bass and the drums. Each has one sample of its own, which goes in the same place in chip memory:
the forest's plucked string, and the village's bell. See forest/player.py for the files."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, n) for n in ('forest', 'village')]
import forest
import player
import village

forest.balance()
forest.SAMPLES['bell'] = (forest.tp.to_bytes(village.bell()), village.STRUCK)
player.write(sys.argv[1], {'forest': (*forest.play(forest.BLOCKS), forest.BLOCKS, 'pluck'), 'village': (*village.play(), village.BLOCKS, 'bell')},
             forest.SAMPLES, (1, forest.MUSIC, forest.MUSIC, forest.MUSIC))

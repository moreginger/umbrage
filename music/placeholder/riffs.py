"""Two more riffs to go with tune 3 (riff A), written the same way: one line per bar,
each note as 'row pitch length', ! for a new bow stroke, ^ for a small accent.

Riff B, for the middle: climbs where tune 3 falls, in quicker notes. A two-bar idea
    is played three times, each a step higher (on D, then F, then G), then turns
    towards A to lead on.
Riff C, for the closing: the biggest, with long high notes over the busier drums,
    falling back to E to lead into tune 3's return.
"""

B_ROOTS = 'D2 D2 F2 F2 G2 G2 A1 A1'.split()
RIFF_B = """
    0 D4 2, 2 F4 2, 4 E4 2, 6 G4 2, 8 F4 6!, 14 E4 2
    0 D4 2, 2 F4 2, 4 E4 2, 6 C4 2, 8 D4 8!
    0 F4 2, 2 A4 2, 4 G4 2, 6 Bb4 2, 8 A4 6!, 14 G4 2
    0 F4 2, 2 A4 2, 4 G4 2, 6 E4 2, 8 F4 8!
    0 G4 2, 2 Bb4 2, 4 A4 2, 6 C5 2, 8 Bb4 6!, 14 A4 2
    0 G4 2, 2 Bb4 2, 4 A4 2, 6 F4 2, 8 G4 8!
    0 A4 4!, 4 G4 2, 6 F4 2, 8 G4 4, 12 E4 4
    0 C#4 4!, 4 E4 4, 8 A4 8!"""

C_ROOTS = 'Bb1 G2 C2 F2 Bb1 G2 A1 A1'.split()
RIFF_C = """
    0 D5 8!, 8 C5 4, 12 A4 4
    0 Bb4 12!, 12 A4 4
    0 C5 8!, 8 Bb4 4, 12 G4 4
    0 A4 14!
    0 D5 8!, 8 C5 4, 12 A4 4
    0 Bb4 6!, 6 C5 2, 8 D5 8!
    0 C#5 8!, 8 A4 4, 12 E4 4
    0 E4 6!, 6 F4 2, 8 E4 8"""

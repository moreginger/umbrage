// What wins and loses a stage. The brother has to reach the shrine at the end. His torch drives the beast off three times. Once it is out, the next attack takes him.
// She has four hearts. When they are gone she falls for a while, and he comes back for her with his torch, which costs one of its three. If it is out, the beast goes after him. She gets up with one, and the other three stay broken.
// At the shrine the beast strikes once more. If she never fell, she steps in and is the one who is hurt. If she did, it is him.
enum {
    LIVES = 4, UP_WITH = 1, DOWN_FOR = 110,                               // her hearts, how many she gets up with, and how long she is down, in updates
    STRIKES = 3, FLARE = 16, SHAKEN = 45,                                 // his torch: how often it drives the beast off, how long it flares, and how long he stands with it held out
    FIRST = 90,                                                           // how long before the beast first comes
    LENGTH = 12, SHRINE = 150,                                            // the stage: how many sections, and where they are heading for in the last one
    LEASH = 220,                                                          // she won't leave him further behind than this
    FULL_ARROW = 2, ANY_ARROW = 1, SWIPE = 1, PARRIED = 2                 // how much of the beast's nerve each takes. When it has none left it runs
};
static const UWORD nerve_of[3] = { 4, 5, 6 }, away_of[3] = { 330, 290, 240 };   // for each third of the stage: how much nerve it comes back with, and how long it stays away, in updates
enum { R_PLAY, R_LAST, R_LOST, R_WON };                                    // R_LAST: they are at the shrine, and it plays by itself
enum { L_CLEAR, L_QUIET, L_COMES, L_LEAPS, L_AFTER };                      // the steps of that: the beast is driven off, it goes quiet, then it comes from ahead
static const char *const wound_name[4] = { "HER LEG", "HER BOW ARM", "HER SICKLE ARM", "HER HEAD" };   // the order they come in
static struct { UWORD on, state, time, life, most, falls, torch, flare, third, gone, wary, step; WORD nerve, from, to; LONG goal; ULONG updates; UWORD hits, scares, drove, saves, slashes, returned; } rules;   // gone: how long until the beast is back. from, to: how far she can go. The last six are only counted
static WORD view_x;                                                        // the left edge of the view
static void rules_start(void) {
    memset(&rules, 0, sizeof rules); rules.on = !cfg.demo && cfg.company; rules.life = rules.most = LIVES; rules.torch = STRIKES; rules.nerve = nerve_of[0]; rules.goal = (START + LENGTH - 1) * 256L + SHRINE;
}
static UWORD rescue(void) { return rules.on && rules.state == R_PLAY && !rules.life && rules.torch && !rules.gone; }   // she is down, and he comes back for her while his torch burns
INLINE UWORD slot_third(UWORD slot) { return slot < START ? 0 : slot >= START + LENGTH ? 2 : (slot - START) * 3 / LENGTH; }

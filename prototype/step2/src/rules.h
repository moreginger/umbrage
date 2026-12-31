// What wins and loses a stage. The brother has to reach the end: a shrine in the forest, and the way out of the village. His torch drives the beast off three times. Once it is out, the next attack takes him.
// She has four hearts. When they are gone she falls for a while, and he comes back for her with his torch, which costs one of its three. If it is out, she stays down: he comes to her all the same, and the beast takes him. Otherwise she gets up with one, and the other three stay broken.
// At the shrine the beast strikes once more. If she never fell, she steps in and is the one who is hurt. If she did, it is him.
enum {
    LIVES = 4, UP_WITH = 2, OUT = 99, DOWN_FOR = 110,                               // her hearts, how many she gets up with, no flame, and how long she is down, in updates
    STRIKES = 3, FLARE = 16, SHAKEN = 45,                                 // his torch: how often it drives the beast off, how long it flares, and how long he stands with it held out
    FOREST_LENGTH = 12, VILLAGE_LENGTH = 16, SHRINE = 150,                // each stage: how many sections, and where they are heading for in the last one of the forest
    CAVE = START + 7, CAVE_LEFT = CAVE * 256 + 100, HIDES = CAVE_LEFT + 20, CAVE_LONG = 120,    // the long fight: the section with the cave, where the cave starts, where her brother hides in it, and how long it is. The beast can't reach him anywhere in it
    FIGHT_VIEW = CAVE * 256 + 88, FIGHT_BACK = CAVE * 256 - 180, FIGHT_FROM = FIGHT_BACK + 12, FIGHT_TO = FIGHT_VIEW + 306,   // the view stays between BACK and VIEW in the meantime, so that he is always in the picture, and she stays within FROM and TO: the branches, the roof of the cave, the way through it, and the ground on both sides
    FIGHT_HITS = 14, FIGHT_AWAY = 75, FIGHT_REST = 330,                    // how many blows it takes, each worth one. How long the beast stays away if the torch drives it off before that, and how long after the last one
    LIES_LONG = 210, LIES_MOST = 500,                                     // she is down, and he can't get between them: how long until the beast goes for him instead, and until it is over either way
    QUIET = 200,                                                          // how long nothing happens as the village starts
    LEASH = 220,                                                          // in the fights at the stable and the gate she can't go further from him than this
    LEFT = 250, REJOINS = 230,                                            // anywhere else she can. Further off than LEFT he stops where he is, as only the scenery near her is known, until she is as near as REJOINS
    HUNTS = 90,                                                           // the beast's next visit is then to him: how long it takes, after the growl and the 2 seconds that follow it, until it reaches him
    FULL_ARROW = 2, ANY_ARROW = 1, SWIPE = 1                 // how much of the beast's nerve each takes. When it has none left it runs
};
static const UWORD nerve_of[3] = { 4, 4, 4 }, away_of[3] = { 330, 290, 240 };   // for each third of the stage: how much nerve it comes back with, and how long it stays away, in updates
#define LENGTH (stage ? VILLAGE_LENGTH : FOREST_LENGTH)
enum { R_PLAY, R_LAST, R_LOST, R_WON };                                    // R_LAST: they are at the shrine, and it plays by itself
enum { BEFORE, FIGHTING, WON };                                           // the long fight
enum { L_CLEAR, L_QUIET, L_COMES, L_LEAPS, L_AFTER };                      // the steps of that: the beast is driven off, it goes quiet, then it comes from behind
static const char *const wound_name[STAGES] = { "HER LEG", "HER BOW ARM" };   // for each stage
static struct { UWORD on, state, time, life, most, falls, torch, flare, third, gone, fight, step; WORD nerve, from, to; LONG goal; ULONG updates; UWORD hits, scares, drove, saves, slashes, rested, fought, leaps, landed, stung, waves, drenched, lies, throws, helped, left, alone, nears; } rules;   // left: he has been left behind, 1 to the left of her or 2 to the right. alone: for how long the beast has been after him there. nears: it is, or is about to be. gone: how long until the beast is back. from, to: how far she can go. rested: the beast has been away after the long fight. fought, leaps, landed: how long the long fight took, how often it leapt, and how often that hit, for the test player. stung: blows the beast has taken in the long fight since it last sprang away. lies: how long she has been down with the beast there. helped: her brother has got to her before the beast did, and she is getting up. The others are only counted
static WORD view_x;                                                        // the left edge of the view
static UWORD torches = STRIKES;                                            // how many strikes his torch has as the stage starts: one fewer if he was hurt at the end of the last one
static void rules_start(void) {
    memset(&rules, 0, sizeof rules); rules.on = !cfg.demo && cfg.company; rules.life = rules.most = LIVES; rules.torch = torches; rules.nerve = nerve_of[0]; rules.goal = stage ? START * 256L + GATE_AT_X + GATE_X + 55 : (START + LENGTH - 1) * 256L + SHRINE;   // in the village: just inside the gate of the tower
    if (stage != FOREST) rules.fight = WON;   // the village has no long fight yet
}
static UWORD beaten_off(void);                                             // the torch, or she, has driven the beast off for now
static UWORD waits_for_him(void) { return rules.on && rules.state == R_PLAY && !rules.life && !beaten_off() && !rules.helped; }   // she is down, and won't get up until he has driven it off
static UWORD doomed(void) { return waits_for_him() && !rules.torch; }     // and he can't
INLINE UWORD slot_third(UWORD slot) { return slot < START ? 0 : slot >= START + LENGTH ? 2 : stage ? (slot - START) * 3 / VILLAGE_LENGTH : (slot - START) * 3 / FOREST_LENGTH; }

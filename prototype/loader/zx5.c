// zx5 in out [routes]     packs a file in the ZX5 format by Einar Saukas (https://github.com/einar-saukas/ZX5), unpacks it again to check, and prints the size.
// The files are in version 1 of the format: the official unpacker reads them with "dzx5 -c". The code here is our own.
// The official packer takes hours for our bigger files, and isn't smaller. This one takes seconds. It goes through the file once and, for each place in it,
// keeps the cheapest ways to have got there: up to "routes" of them, each with its own three remembered offsets, as those decide what is cheap later on.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef unsigned char u8;
enum { MOST = 1 << 21, FURTHEST = 256 * 255 };
enum { LITERAL, LAST, SECOND, THIRD, NEW };                                 // a byte as it is, or a copy: from one of the three offsets used last, or from a new one
typedef struct { int cost, from, route, r1, r2, r3, run, kind, len; } Step;  // cost is in bits. from, route: the step before. run: how many literals so far
static u8 *in, out[MOST], check[MOST]; static int n, on, routes = 200, *count, bits_for[MOST]; static Step *all;

static void add(int at, const Step *x) {                                    // keeps them in order of cost, and only the best of those that will act alike
    Step *v = all + (long)at * routes; int c = count[at], i; if (c == routes && v[c - 1].cost <= x->cost) return;
    for (i = 0; i < c; i++) if (v[i].r1 == x->r1 && v[i].r2 == x->r2 && v[i].r3 == x->r3 && !v[i].run == !x->run && (!x->run || v[i].run == x->run || v[i].cost < x->cost)) {
        if (v[i].cost <= x->cost) return; memmove(v + i, v + i + 1, (c - i - 1) * sizeof *v); c--; break; }
    if (c == routes) c--; for (i = c; i > 0 && v[i - 1].cost > x->cost; i--) v[i] = v[i - 1]; v[i] = *x; count[at] = c + 1;
}
static int alike(int at, int offset) { int l = 0; if (offset <= 0 || offset > at) return 0; while (at + l < n && in[at + l] == in[at + l - offset]) l++; return l; }
static int shorter(int t, int least) { return t <= 64 ? t - 1 : t <= 256 ? t - 8 : t / 2 < least && t > least ? least : t / 2; }   // not every length of a long copy is tried

static int bit_at, bits_left; static void bit(int b) { if (!bits_left) { bit_at = on; out[on++] = 0; bits_left = 8; } out[bit_at] |= b << --bits_left; }
static void number(int v, int short_start) {                               // Elias gamma: a 0 before each more bit, and a 1 at the end. short_start: the first of those was stored elsewhere
    int t = 1; while (t * 2 <= v) t *= 2; if (t == 1) { if (!short_start) bit(1); return; }
    while (t > 1) { t >>= 1; if (!short_start) bit(0); short_start = 0; bit((v & t) != 0); } bit(1);
}
static int read_at, held, held_bits; static int get(void) { if (!held_bits) { held = out[read_at++]; held_bits = 8; } return held >> --held_bits & 1; }
static int get_number(int stop) { int v = 1; while (!stop) { v = v * 2 + get(); stop = get(); } return v; }

static void search(void) {
    static int head[65536], length[4096], offset[4096]; int *before = malloc(4 * (n + 1)); memset(head, -1, sizeof head);
    all[0] = (Step){ -1, -1, 0, 1, -1, -1, 0, 0, 0 }; count[0] = 1;
    for (int i = 0; i < n; i++) {
        Step *here = all + (long)i * routes, y; int pair = i + 1 < n ? in[i] | in[i + 1] << 8 : -1, found = 0, best = 1;
        if (pair >= 0) for (int j = head[pair]; j >= 0 && i - j <= FURTHEST; j = before[j]) {   // for each length, the nearest place to copy from is the cheapest
            if (i + best < n && in[j + best] != in[i + best]) continue; int l = alike(i, i - j); if (l > best) { best = l; if (found < 4096) { length[found] = l; offset[found++] = i - j; } if (l > 2000) break; } }
        for (int k = 0; k < count[i]; k++) {
            Step x = here[k]; if (i && x.cost > here[0].cost + 40) break;
            y = x; y.from = i; y.route = k; y.run++; y.kind = LITERAL; y.len = 1; y.cost += 8 + (x.run ? bits_for[y.run] - bits_for[x.run] : 2); add(i + 1, &y); if (!i) continue;
            for (int q = LAST; q <= THIRD; q++) {
                int o = q == LAST ? x.r1 : q == SECOND ? x.r2 : x.r3, l = alike(i, o); if (!l || (q == LAST && !x.run)) continue;
                y = x; y.from = i; y.route = k; y.run = 0; y.kind = q; if (q > LAST) { y.r1 = o; y.r2 = x.r1; } if (q == THIRD) y.r3 = x.r2;
                for (; l > 0; l = shorter(l, 0)) { y.len = l; y.cost = x.cost + (q == LAST ? 1 : 3) + bits_for[l]; add(i + l, &y); } }
            for (int z = 0, least = 2; z < found; least = length[z++] + 1) {
                int o = offset[z]; if (o == x.r1 && x.run) continue; y = x; y.from = i; y.route = k; y.run = 0; y.kind = NEW; y.r1 = o; y.r2 = x.r1; y.r3 = x.r2;
                for (int l = length[z]; l >= least; l = shorter(l, least)) { y.len = l; y.cost = x.cost + 10 + bits_for[(o - 1) / 256 + 1] + bits_for[l - 1]; add(i + l, &y); } } }
        if (pair >= 0) { before[i] = head[pair]; head[pair] = i; } }
}
static void store(void) {
    static Step way[MOST]; int q = 0, at = 0; for (int p = n, k = 0; p > 0;) { Step x = all[(long)p * routes + k]; way[q++] = x; p = x.from; k = x.route; }
    while (q > 0) { Step x = way[--q];
        if (x.kind == LITERAL) { int run = 1; while (q > 0 && way[q - 1].kind == LITERAL) { run++; q--; } if (at) bit(0); number(run, 0); memcpy(out + on, in + at, run); on += run; at += run; continue; }
        if (x.kind == LAST) { bit(0); number(x.len, 0); } else if (x.kind < NEW) { bit(1); bit(0); bit(x.kind == THIRD); number(x.len, 0); }
        else { bit(1); bit(1); bit(x.len == 2); number((x.r1 - 1) / 256 + 1, 0); out[on++] = 255 - (x.r1 - 1) % 256; number(x.len - 1, 1); }
        at += x.len; }
    bit(1); bit(1); bit(1); number(256, 0);
}
static int unpacked(void) {
    int o1 = 1, o2 = 0, o3 = 0, p = 0, l = get_number(get()), copied = 0; while (l--) check[p++] = out[read_at++];
    for (;;) {
        if (!get()) { l = get_number(get()); if (copied) { while (l--) check[p++] = out[read_at++]; copied = 0; continue; } }   // after a copy, 0 means literals. After literals, the last offset
        else if (!get()) { int o = o2; if (get()) { o = o3; o3 = o2; } o2 = o1; o1 = o; l = get_number(get()); }
        else { int two = get(), m = get_number(get()); if (m == 256) return p; o3 = o2; o2 = o1; o1 = m * 256 - out[read_at++]; l = get_number(two) + 1; }
        copied = 1; while (l--) { check[p] = check[p - o1]; p++; } }
}
int main(int c, char **v) {
    if (c < 3) { fprintf(stderr, "zx5 in out [routes]\n"); return 1; }
    FILE *f = fopen(v[1], "rb"); if (!f) { perror(v[1]); return 1; } in = malloc(MOST); n = fread(in, 1, MOST / 2, f); fclose(f); if (c > 3) routes = atoi(v[3]); if (!n) { fprintf(stderr, "nothing to pack\n"); return 1; }
    for (int i = 1; i < MOST; i++) { int b = 1, x = i; while (x >>= 1) b += 2; bits_for[i] = b; }
    all = malloc(sizeof *all * routes * (n + 1L)); count = calloc(n + 1, sizeof *count); if (!all || !count) { fprintf(stderr, "not enough memory\n"); return 1; }
    search(); store(); if (unpacked() != n || memcmp(check, in, n)) { fprintf(stderr, "it doesn't unpack to the same file\n"); return 1; }
    f = fopen(v[2], "wb"); if (!f || fwrite(out, 1, on, f) != on || fclose(f)) { perror(v[2]); return 1; } printf("%d %d\n", n, on);
}

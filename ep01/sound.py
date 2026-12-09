"""Make every sfx tag in script.md as a wav + the music bed. Runs in the lemo-opuscar WSL venv:
  cd /mnt/c/Users/Toms/Projects/arion-video/lemo-opuscar && .venv/bin/python /mnt/c/.../ep01/sound.py
Out: ep01/sfx/<tag>.wav (48 kHz mono), ep01/music/<cue>.wav (48 kHz stereo).
AMBIENT tags are 12 s loops the renderer tiles under a whole shot; the rest are one-shot hits."""
import json, os, sys
import numpy as np
import soundfile as sf

sys.path.insert(0, ".")
from core.audio import sfx as X
from core.audio import sampler as S

SR = X.SR
HERE = os.path.dirname(os.path.abspath(__file__))
rng = np.random.default_rng(11)
t_, noise, lp, hp, bp, norm, env = X.t_, X.noise, X.lp, X.hp, X.bp, X.norm, X.env_exp
AMBIENT = {"void_wind", "wall_hum", "stove_tick", "city_hum", "dawn_birds", "market_morning", "clock_wall",
           "dusk_crowd", "night_hum", "wind", "night_wind", "guild_room", "tools"}


def mix(*xs):
    n = max(len(x) for x in xs); out = np.zeros(n)
    for x in xs: out[:len(x)] += x
    return out


def pad(x, d):
    out = np.zeros(int(d * SR)); out[:min(len(x), len(out))] = x[:len(out)]; return out


def at(out, x, sec, g=1.0):
    i = max(0, int(sec * SR)); n = min(len(x), len(out) - i)
    if n > 0: out[i:i + n] += x[:n] * g
    return out


def loopable(x, fade=1.0):
    """Crossfade the tail into the head so np.tile is seamless."""
    f = int(fade * SR); w = np.linspace(0, 1, f)
    y = x[:-f].copy(); y[:f] = y[:f] * w + x[-f:] * (1 - w); return y


def wind(d=13, lo=150, hi=900, rate=.13):
    n = noise(d); tt = t_(d); out = np.zeros_like(n); blk = 2400
    for i in range(0, len(n), blk):
        f = lo + (hi - lo) * (.5 + .5 * np.sin(2 * np.pi * rate * i / SR + np.sin(i / SR * .31) * 2))
        j = min(len(n), i + blk); out[i:j] = bp(n[max(0, i - 4800):j], f * .6, f * 1.6)[-(j - i):]
    return norm(out * (.7 + .3 * np.sin(2 * np.pi * .07 * tt)))


def hum(d=13, f=55):
    tt = t_(d)
    x = sum(a * np.sin(2 * np.pi * f * k * tt + k) for k, a in [(1, 1), (2, .4), (3, .25), (5, .1)])
    return norm(x * (.85 + .15 * np.sin(2 * np.pi * .2 * tt)) + lp(X.brown(d), 120) * .3)


def tick(v=1.0, p=1.0):
    d = .03; tt = t_(d)
    return norm(hp(noise(d), 3000) * env(d, .002) + np.sin(2 * np.pi * 3400 * p * tt) * env(d, .004) * .6) * v


def crowd(d=13, n_voices=26, bright=1.0):
    """Murmur: band-passed noise bursts with syllable-rate envelopes."""
    out = np.zeros(int(d * SR))
    for _ in range(n_voices):
        s = rng.uniform(0, d - 2); L = rng.uniform(.8, 2.5); tt = t_(L)
        f = rng.uniform(300, 900) * bright
        syl = np.abs(np.sin(2 * np.pi * rng.uniform(3, 5.5) * tt)) ** 2 * np.sin(np.pi * tt / L)
        at(out, bp(noise(L), f, f * 2.2) * syl, s, rng.uniform(.3, 1))
    return norm(mix(lp(out, 2500), lp(X.brown(d), 300) * .15))


def birds(d=13):
    out = np.zeros(int(d * SR))
    for _ in range(14):
        s = rng.uniform(0, d - 1); f0 = rng.uniform(2500, 4200)
        for k in range(rng.integers(2, 5)):
            L = rng.uniform(.05, .12); tt = t_(L)
            f = f0 * (1 + .25 * np.sin(np.pi * tt / L) * rng.choice([-1, 1]))
            at(out, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / L) ** 2, s + k * .14, rng.uniform(.2, .6))
    return norm(mix(out, wind(d, 200, 500) * .15))


def footsteps(n=6, gap=.48, v=1.0):
    out = np.zeros(int((n * gap + .4) * SR))
    for k in range(n):
        d = .12; tt = t_(d)
        s = lp(noise(d), 900) * env(d, .018) + np.sin(2 * np.pi * 90 * tt) * env(d, .02) * .6 + hp(noise(d), 3000) * env(d, .006) * .2
        at(out, s, k * gap + rng.uniform(-.02, .02), rng.uniform(.7, 1))
    return norm(out) * v


def shimmer(d=2.5, base=880):
    tt = t_(d); x = np.zeros_like(tt)
    for k, f in enumerate([1, 1.5, 2, 2.67, 3, 4]):
        x += np.sin(2 * np.pi * base * f * tt * (1 + .002 * np.sin(2 * np.pi * (5 + k) * tt))) / (k + 1)
    e = np.minimum(1, tt / .4) * np.exp(-tt / (d * .45))
    return norm(x * e + hp(noise(d), 6000) * e * .05)


def paper(d=.6):
    tt = t_(d); crk = hp(noise(d), 2000) * (rng.random(len(tt)) > .97) * 2
    return norm(lp(crk, 9000) + bp(noise(d), 1500, 6000) * np.sin(np.pi * tt / d) * .4)


def music_box(d=4.0):
    out = np.zeros(int(d * SR))
    for k, p in enumerate(["E6", "G6", "B6", "A6", "E6", "D6", "E6"]):
        at(out, S.note("glockenspiel", p, .8, vel=.4), .18 + k * .42, .5)
    return norm(out)


def door_bell():
    return norm(mix(S.note("hand_chimes", "A5", 1.4, vel=.5), np.pad(S.note("hand_chimes", "E6", 1.2, vel=.4), (int(.12 * SR), 0)) * .7))


def clock_wall(d=13):
    out = np.zeros(int(d * SR))
    for rate, p, g in [(1.0, 1.0, 1), (1.33, 1.3, .6), (.75, .8, .7), (2.0, 1.6, .35), (1.5, .9, .45)]:
        ph = rng.uniform(0, 1 / rate)
        for k in np.arange(ph, d, 1 / rate):
            at(out, tick(g, p * rng.uniform(.97, 1.03)), k)
    return norm(out)


def gasp():
    d = .55; tt = t_(d)
    return norm(bp(noise(d), 700, 3500) * np.minimum(1, tt / .08) * env(d, .14))


def breath():
    d = 2.6; tt = t_(d)
    e = np.sin(np.pi * np.clip(tt / 1.0, 0, 1)) ** 2 + np.sin(np.pi * np.clip((tt - 1.3) / 1.2, 0, 1)) ** 2 * .7
    return norm(bp(noise(d), 400, 2400) * e)


def pen_scratch(d=1.8):
    tt = t_(d); strokes = (np.sin(2 * np.pi * 3.1 * tt) > -.2).astype(float)
    return norm(bp(noise(d), 2500, 7000) * strokes * (.6 + .4 * np.abs(np.sin(2 * np.pi * 7 * tt))))


def make():
    T = {}
    T["void_wind"] = mix(wind(13, 80, 400, .08) * .9, hum(13, 41) * .25)
    T["wall_hum"] = mix(hum(13, 36) * .8, wind(13, 60, 200) * .2)
    T["chimes"] = mix(*[np.pad(S.note("hand_chimes", p, 2.5, vel=.35), (int(k * .35 * SR), 0)) for k, p in enumerate(["E5", "B5", "G#5", "E6"])])
    T["fall_whoosh"] = mix(X.whoosh(1.6) * .8, X.rumble(1.6) * .5)
    T["voice_shimmer"] = mix(shimmer(3.0, 220) * .7, hum(3, 55) * .3)
    T["snap_silence"] = np.concatenate([mix(X.thump(1, 50), hp(noise(.25), 2000) * env(.25, .01)), np.zeros(int(.6 * SR))])
    T["gasp"] = gasp()
    T["stove_tick"] = mix(np.zeros(int(13 * SR)), *[np.pad(tick(rng.uniform(.3, .7), .5), (int(s * SR), 0)) for s in rng.uniform(0, 12.5, 9)], lp(X.brown(13), 200) * .2)
    T["city_hum"] = mix(wind(13, 100, 300, .05) * .5, lp(crowd(13, 10, .7), 600) * .5)
    T["title_hit"] = mix(X.ignite(1) * .8, np.pad(S.note("tubular_bells", "E3", 3, vel=.7), (int(.05 * SR), 0)) * .6)
    T["dawn_birds"] = birds()
    T["market_morning"] = mix(crowd(13, 22, 1.0) * .7, birds(13) * .15)
    T["crate_thud"] = mix(X.thump(1, 85), X.clack(.6, .4))
    T["footsteps"] = footsteps()
    T["clock_wall"] = clock_wall()
    T["tools"] = mix(*[np.pad(tick(rng.uniform(.2, .6), rng.uniform(.6, 1.4)), (int(s * SR), 0)) for s in rng.uniform(0, 12.5, 30)], np.zeros(int(13 * SR)))
    T["paper"] = paper()
    T["door_bell"] = door_bell()
    T["clock_wall_stop"] = np.concatenate([clock_wall(1.5)[:int(1.5 * SR)] * np.linspace(1, .6, int(1.5 * SR)), np.zeros(int(1.2 * SR))])
    T["dusk_crowd"] = mix(crowd(13, 34, .9) * .8, birds(13) * .05)
    T["echo_sight"] = mix(shimmer(2.2, 660) * .6, X.whoosh(1.2) * .3)
    T["music_box"] = music_box()
    T["double_world"] = mix(shimmer(4, 110) * .5, X.rumble(4) * .6, X.whoosh(4) * .3)
    T["breath"] = breath()
    T["night_hum"] = mix(hum(13, 48) * .25, wind(13, 120, 400, .06) * .4)
    T["wind"] = wind(13, 250, 1200, .15)
    T["night_wind"] = wind(13, 150, 700, .1)
    T["pen_scratch"] = pen_scratch()
    T["door_bang"] = mix(X.thump(1, 60), X.creak(.5))
    T["paper_bag"] = paper(.9) * .8
    T["candle_bend"] = mix(X.whoosh(.9) * .4, shimmer(.9, 330) * .3)
    T["gold_rise"] = mix(shimmer(3.5, 440) * .8, X.rumble(3.5) * .3)
    T["whiteout"] = mix(X.ignite(1) * .6, hp(noise(1.8), 2500) * env(1.8, .5) * .3)
    T["guild_room"] = mix(lp(X.brown(13), 150) * .5, clock_wall(13) * .08)
    os.makedirs(os.path.join(HERE, "sfx"), exist_ok=True)
    for k, x in T.items():
        x = np.asarray(x, np.float64)
        if k in AMBIENT and len(x) > 12.5 * SR:
            x = loopable(x[:int(13 * SR)])
        x = norm(x, .5 if k in AMBIENT else .9)
        sf.write(os.path.join(HERE, "sfx", f"{k}.wav"), x.astype(np.float32), SR)
    return T


def music():
    """Original cues: quiet piano + low strings, gold motif E-B-G-F#. Stereo 48k."""
    os.makedirs(os.path.join(HERE, "music"), exist_ok=True)
    motif = ["E4", "B4", "G4", "F#4"]
    chords = [["E2", "B2"], ["C2", "G2"], ["G2", "D3"], ["D2", "A2"]]

    def bed(bars, tempo_bar=4.0, piano=True, high=False):
        ev = []
        for b in range(bars):
            t0 = b * tempo_bar; ch = chords[b % 4]
            for p in ch:
                ev.append({"t": t0, "inst": "cellos", "pitch": p, "dur": tempo_bar + .3, "vel": .35, "pan": -.2, "attack": .8})
            ev.append({"t": t0, "inst": "violas", "pitch": ch[1].replace("2", "3").replace("3", "4") if high else ch[1].replace("2", "3"),
                       "dur": tempo_bar + .3, "vel": .25, "pan": .25, "attack": 1.0})
            if piano and b % 2 == 0:
                for k, p in enumerate(motif):
                    ev.append({"t": t0 + k * 1.0, "inst": "piano", "pitch": p if b % 4 == 0 else p.replace("4", "5"), "dur": 1.6, "vel": .32, "pan": 0})
        return S.render(ev, dur=bars * tempo_bar + 3)

    cues = {"theme": bed(8, piano=True), "dark": bed(8, piano=False), "warm": bed(8, piano=True, high=True)}
    for k, x in cues.items():
        x = np.asarray(x); x = x / max(1e-9, np.abs(x).max()) * .5
        sf.write(os.path.join(HERE, "music", f"{k}.wav"), x.astype(np.float32), SR)


if __name__ == "__main__":
    shots = json.load(open(os.path.join(HERE, "shots.json"), encoding="utf-8"))
    tags = {t for s in shots for t in s["sfx"]}
    T = make()
    missing = tags - set(T)
    assert not missing, f"sfx tags with no sound: {sorted(missing)}"
    music()
    print(f"{len(T)} sfx, all {len(tags)} script tags covered; music: theme dark warm")

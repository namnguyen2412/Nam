#!/usr/bin/env python3
"""Gieo quẻ làm nhạc thư giãn "hòa tấu": nhiều nhạc cụ, mỗi quái một tiếng.

Một quẻ có 6 quái để chọn nhạc cụ:
    hạ quái              -> nhạc cụ hát đoạn lời
    thượng quái          -> nhạc cụ hát điệp khúc
    hỗ quái dưới (hào 2-4) -> bè phụ (đi song song giai điệu)
    hỗ quái trên (hào 3-5) -> tiếng lấp lánh (chuông, kalimba, celesta...)
    quẻ biến, thượng     -> nhạc cụ dạo đầu và đoạn lắng
    quẻ biến, hạ         -> tiếng nền (pad, hợp xướng)
Luôn có: piano, guitar, bass, đàn hạc, chuông xoay (chuông chùa), bộ gõ, tiếng sóng, tiếng chim.

Bài lên dần: dạo đầu thưa -> lời 1 -> điệp khúc -> lời 2 có bè phụ -> điệp khúc có
lấp lánh -> lắng (chuông xoay, đàn hạc) -> điệp khúc cuối đầy đủ, nâng giọng nếu có hào
động -> kết. Câu nào cũng vươn lên rồi cúi xuống như lúa chín.

Chạy: python3 gieo_que_hoa_tau.py [thư_mục_ra]
Dựng lại từ quẻ cũ: python3 gieo_que_hoa_tau.py --tu <thư_mục>/que.json
"""
import datetime
import json
import os
import secrets
import sys

import mido
import numpy as np

from gieo_que_lam_nhac import TRI_IMAGE, TRIGRAMS, cast, read_cast, draw, slug
from gieo_que_nhac_cuon import rhythm, phrase4
from gieo_que_ban_nhac import Song, render, MAJOR, MINOR, YANG_TRI, ROOT, PPQ

ORDER = ["Càn", "Đoài", "Ly", "Chấn", "Tốn", "Khảm", "Cấn", "Khôn"]
# quái -> vai -> (tên, chương trình GM, nốt thấp nhất, có nhấn nhá kiểu Việt)
FAMILY = {
    "Càn":  {"lead": ("Piano", 0, 55, False), "counter": ("Kèn cor", 60, 50, False),
             "sparkle": ("Chuông glockenspiel", 9, 72, False), "pad": ("Hợp xướng", 52, 48, False)},
    "Đoài": {"lead": ("Sáo trúc", 73, 62, False), "counter": ("Clarinet", 71, 52, False),
             "sparkle": ("Kalimba", 108, 64, False), "pad": ("Pad ấm", 89, 48, False)},
    "Ly":   {"lead": ("Guitar thép", 25, 52, False), "counter": ("Oboe", 68, 58, False),
             "sparkle": ("Celesta", 8, 67, False), "pad": ("Pad pha lê", 92, 48, False)},
    "Chấn": {"lead": ("Đàn tranh", 107, 55, True), "counter": ("Dây gảy pizzicato", 45, 50, False),
             "sparkle": ("Trống thép", 114, 60, False), "pad": ("Dàn dây", 48, 48, False)},
    "Tốn":  {"lead": ("Sáo bè", 75, 62, False), "counter": ("Đàn hạc", 46, 50, False),
             "sparkle": ("Hộp nhạc", 10, 67, False), "pad": ("Pad hào quang", 94, 48, False)},
    "Khảm": {"lead": ("Đàn nhị", 40, 58, True), "counter": ("Cello", 42, 43, False),
             "sparkle": ("Vibraphone", 11, 60, False), "pad": ("Dàn dây chậm", 49, 48, False)},
    "Cấn":  {"lead": ("Guitar nylon", 24, 50, False), "counter": ("Sáo dọc trầm", 77, 55, True),
             "sparkle": ("Chuông ống", 14, 60, False), "pad": ("Hợp xướng ngân", 53, 48, False)},
    "Khôn": {"lead": ("Đàn t'rưng", 12, 55, False), "counter": ("Bassoon", 70, 43, False),
             "sparkle": ("Ocarina", 79, 67, False), "pad": ("Pad đất", 88, 48, False)},
}
# Bản cổ phong: nhạc cụ xưa (tên Việt gần nhất với tiếng nhạc cụ có trong bộ âm thanh GM)
FAMILY_CO = {
    "Càn":  {"lead": ("Đàn tam thập lục", 15, 55, False), "counter": ("Kèn bầu", 111, 55, True),
             "sparkle": ("Chuông nhỏ", 112, 67, False), "pad": ("Hợp xướng", 52, 48, False)},
    "Đoài": {"lead": ("Sáo trúc", 73, 62, False), "counter": ("Đàn nguyệt", 106, 50, True),
             "sparkle": ("Đàn t'rưng", 12, 64, False), "pad": ("Pad ấm", 89, 48, False)},
    "Ly":   {"lead": ("Đàn nguyệt", 106, 52, True), "counter": ("Tiêu (sáo dọc)", 77, 55, True),
             "sparkle": ("Chuông ống", 14, 62, False), "pad": ("Dàn dây", 48, 48, False)},
    "Chấn": {"lead": ("Đàn tranh", 107, 55, True), "counter": ("Đàn nhị", 110, 55, True),
             "sparkle": ("Mõ gỗ", 115, 64, False), "pad": ("Dàn dây chậm", 49, 48, False)},
    "Tốn":  {"lead": ("Sáo bè", 75, 62, False), "counter": ("Đàn tam thập lục", 15, 50, False),
             "sparkle": ("Chuông gió", 112, 72, False), "pad": ("Pad hào quang", 94, 48, False)},
    "Khảm": {"lead": ("Đàn nhị", 110, 58, True), "counter": ("Tiêu (sáo dọc)", 77, 52, True),
             "sparkle": ("Đàn t'rưng", 12, 60, False), "pad": ("Dàn dây chậm", 49, 48, False)},
    "Cấn":  {"lead": ("Tiêu (sáo dọc)", 77, 57, True), "counter": ("Đàn nguyệt", 106, 48, True),
             "sparkle": ("Chuông ống", 14, 60, False), "pad": ("Hợp xướng ngân", 53, 48, False)},
    "Khôn": {"lead": ("Đàn t'rưng", 12, 55, False), "counter": ("Kèn bầu", 111, 52, True),
             "sparkle": ("Mõ gỗ", 115, 60, False), "pad": ("Pad đất", 88, 48, False)},
}
TAIKO = 14
# kênh MIDI
VERSE, HOOK, PIANO, GTR, BASS, STR, COLOR, COUNTER, SPARK = 0, 1, 2, 3, 4, 5, 6, 7, 8
DRUM, PAD, BOWL, NATURE, HARP = 9, 10, 11, 12, 13
PANS = {VERSE: 48, HOOK: 64, PIANO: 56, GTR: 86, BASS: 64, STR: 76, COLOR: 40,
        COUNTER: 82, SPARK: 30, PAD: 64, BOWL: 70, NATURE: 20, HARP: 96}
VIBRATO = {73, 75, 40, 42, 49, 52, 53, 60, 68, 71, 70, 77}


class Band(Song):
    def write(self, path, programs, volumes):
        mid = mido.MidiFile(ticks_per_beat=PPQ)
        tr = mido.MidiTrack()
        mid.tracks.append(tr)
        tr.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(self.bpm), time=0))
        for ch, prog in programs.items():
            for msg in (mido.Message("program_change", channel=ch, program=prog),
                        mido.Message("control_change", channel=ch, control=7, value=volumes.get(ch, 100)),
                        mido.Message("control_change", channel=ch, control=91, value=70),
                        mido.Message("control_change", channel=ch, control=10, value=PANS.get(ch, 64))):
                tr.append(msg.copy(time=0))
            if prog in VIBRATO:
                tr.append(mido.Message("control_change", channel=ch, control=1, value=30, time=0))
        tr.append(mido.Message("control_change", channel=DRUM, control=7, value=volumes.get(DRUM, 90), time=0))
        tick_s = 60 / self.bpm / PPQ
        last = 0
        for t, _, msg in sorted(self.ev, key=lambda e: (e[0], e[1])):
            tick = int(round(t / tick_s))
            tr.append(msg.copy(time=max(0, tick - last)))
            last = max(last, tick)
        mid.save(path)


def six_trigrams(main, changed):
    b = main["bits"]
    return {
        "lead": main["lower"], "hook": main["upper"],
        "counter": TRIGRAMS[tuple(b[1:4])], "sparkle": TRIGRAMS[tuple(b[2:5])],
        "color": changed["upper"], "pad": changed["lower"],
    }


def pick(tri, role, used, fam=None):
    """Lấy nhạc cụ của quái cho vai; trùng thì lấy của quái kế tiếp."""
    fam = fam or FAMILY
    fam_role = "lead" if role in ("lead", "hook", "color") else role
    i = ORDER.index(tri)
    for k in range(8):
        name, prog, low, bend = fam[ORDER[(i + k) % 8]][fam_role]
        if prog in used or (prog in (0, 24) and fam_role != "lead"):
            continue
        used.add(prog)
        return name, prog, low, bend, ORDER[(i + k) % 8]
    return fam[tri][fam_role] + (tri,)


def compose(lines, seed, style="hoa_tau"):
    co = style == "co_phong"
    rng = np.random.default_rng(seed)
    main, changed, moving = read_cast(lines)
    mode_name, scale, chords = MAJOR if main["lower"] in YANG_TRI else MINOR
    root = 33 + ROOT[main["lower"]]
    yang = sum(main["bits"])
    bpm = 80 + 3 * yang
    e8 = 60 / bpm / 2
    bar = 8 * e8
    ai = mode_name.startswith("Ai")

    tris = six_trigrams(main, changed)
    used = {32, 46, 14, 48, 123}         # bass, đàn hạc, chuông, dây đệm, tiếng chim: luôn có
    if co:
        used = {32, 14, 123}
    inst = {}
    for role in ("hook", "lead", "counter", "sparkle", "color", "pad"):
        inst[role] = pick(tris[role], role, used, FAMILY_CO if co else FAMILY)
    role_progs = {inst[r][1] for r in inst}
    if co:   # đệm: tam thập lục, đàn nguyệt, đàn tranh rải
        comp1 = next((p for p in (15, 107, 46, 24) if p not in role_progs), 46)
        comp2 = next((p for p in (106, 107, 46, 24) if p not in role_progs | {comp1}), 24)
        gliss = next((p for p in (107, 46, 15, 24) if p not in role_progs | {comp1, comp2}), 107)
    else:
        comp1, comp2, gliss = 0, 25 if 24 in (inst["lead"][1], inst["hook"][1]) else 24, 46
    vlow, vbend = inst["lead"][2], inst["lead"][3]
    hlow, hbend = inst["hook"][2], inst["hook"][3]

    hook = phrase4(rhythm(main["bits"]), rng, 7)
    verse = phrase4(rhythm(changed["bits"] if moving else main["bits"][::-1]), rng, 5)
    song = Band(bpm, rng)
    N = song.note

    def midi(deg, shift, low):
        o, i = divmod(deg, 5)
        p = root + shift + 12 * (o + 1) + scale[i]
        while p < low:
            p += 12
        return p

    def penta(shift, lo, hi):
        return [p for p in range(lo, hi + 1) if (p - root - shift) % 12 in scale]

    def chord(ci, shift):
        r, q = chords[ci % 4]
        base = root + shift + r
        return base, [base + 24, base + 24 + (4 if q == "M" else 3), base + 24 + 7]

    def melody(phr, t0, ch, low, vel, shift, bend, octv=0):
        for (s, l), d, off in phr:
            p = midi(d, shift, low) + 12 * octv
            N(ch, t0 + (s + off) * e8, l * e8 * 0.95, p, vel, bend and l >= 2 and (ai or rng.random() < 0.4))

    counter_prev = [None]

    def counter(t0, bars, shift, vel):
        low = max(inst["counter"][2], 48)
        for b in range(bars):
            _, tri = chord(b, shift)
            for half in (0, 1):
                pcs = {p % 12 for p in tri}
                cands = [q for q in range(low, low + 17) if q % 12 in pcs]
                prev = counter_prev[0] if counter_prev[0] is not None else cands[len(cands) // 2]
                p = min(cands, key=lambda c: (abs(c - prev), rng.random()))
                if half == 1 and p == prev and len(cands) > 1:
                    p = sorted(cands, key=lambda c: abs(c - prev))[1]
                counter_prev[0] = p
                N(COUNTER, t0 + b * bar + half * 4 * e8, 4 * e8 * 0.98, p, vel)

    spark_pat = [rng.random() < 0.6 for _ in range(16)]
    spark_pat[0] = True

    def sparkle(t0, bars, shift, vel, dense):
        notes = penta(shift, inst["sparkle"][2] + 5, inst["sparkle"][2] + 22)
        if dense:  # mẫu lặp mỗi 2 ô nhịp cho dễ nhớ
            walk = [notes[(3 + k * 2 + (k // 4)) % len(notes)] for k in range(16)]
            for b in range(bars):
                for k in range(8):
                    if spark_pat[(b % 2) * 8 + k]:
                        N(SPARK, t0 + b * bar + k * e8, e8 * 1.5, walk[(b % 2) * 8 + k], vel)
        else:      # chuông gió: thưa, ngẫu nhiên
            for _ in range(bars * 3):
                N(SPARK, t0 + rng.uniform(0, bars * bar), 1.5, rng.choice(notes), vel * rng.uniform(0.5, 1))

    def harp_gliss(t_end, shift):
        notes = penta(shift, root + shift + 24, root + shift + 60)
        step = (4 * e8) / len(notes)
        for k, p in enumerate(notes):
            N(HARP, t_end - 4 * e8 + k * step, 1.5, p, 55 + k)

    def bowl(t, shift, vel=70):
        N(BOWL, t, 6.0, root + shift + 36, vel)

    def birds(t0, span, count):
        for _ in range(count):
            N(NATURE, t0 + rng.uniform(0, span), rng.uniform(0.3, 0.9), int(rng.integers(72, 84)), 45)

    def drums(tb, level, fill=False):
        if co:   # phách, mõ, trống chùa
            for s_, v in ((0, 80), (3, 66), (6, 72)):
                N(DRUM, tb + s_ * e8, e8, 75, v * level)              # phách
            for s_ in range(8):
                N(DRUM, tb + s_ * e8, e8 / 2, 76 if s_ % 2 else 77, (40 if s_ % 2 else 52) * level)   # mõ
            N(DRUM, tb, e8 * 2, 41, 70 * level)                       # trống
            if level >= 0.9:
                N(TAIKO, tb, bar, root + 12, 72)                       # trống chùa
                N(DRUM, tb + 4 * e8, e8 * 2, 43, 55)
            if fill:
                for k, p in enumerate((45, 43, 41, 41)):
                    N(DRUM, tb + (4 + k) * e8, e8, p, 70)
            return
        if level >= 0.9:   # điệp khúc: trống đầy đủ
            for s in (0, 3, 6):
                N(DRUM, tb + s * e8, e8, 36, 92)
            for s in (2, 6):
                N(DRUM, tb + s * e8, e8, 38, 72)
            for s in range(8):
                N(DRUM, tb + s * e8, e8 / 2, 42, 50 if s % 2 else 36)
            N(DRUM, tb + 4 * e8, e8, 54, 40)
            if fill:
                for k, p in enumerate((48, 47, 45, 43)):
                    N(DRUM, tb + (4 + k) * e8, e8, p, 72)
        else:              # đoạn lời: bộ gõ tay mềm (conga, bongo, lắc)
            for s, p, v in ((0, 64, 70), (3, 63, 55), (5, 62, 45), (6, 64, 62), (7, 63, 42)):
                N(DRUM, tb + s * e8, e8, p, v * level)
            for s in range(8):
                N(DRUM, tb + s * e8, e8 / 2, 70, (48 if s % 2 else 30) * level)
            N(DRUM, tb, e8, 36, 60 * level)

    def backing(t0, bars, shift, kind):
        for b in range(bars):
            tb = t0 + b * bar
            r, tri = chord(b, shift)
            nxt, _ = chord(b + 1, shift)
            if kind != "soft":
                for s, p in ((0, r + 12), (3, r + 12), (6, r + 19)):
                    N(BASS, tb + s * e8, 2.6 * e8, p, 88)
                if kind == "full":
                    N(BASS, tb + 7 * e8, e8 * 0.9, nxt + 12 + (2 if nxt > r else -1), 72)
            if kind == "soft":
                N(PIANO, tb, bar, r + 12, 52)
                for k, p in enumerate(tri):
                    N(PIANO, tb + k * e8, bar - k * e8, p + 12, 44)
            else:
                N(PIANO, tb, bar * 0.9, r + 12, 58)
                for s in (0, 3, 6) if kind == "light" else (0, 2, 3, 5, 6):
                    for p in tri:
                        N(PIANO, tb + s * e8, e8 * 1.6, p + 12, 52 if kind == "light" else 58)
            if kind == "light":
                arp = [tri[0], tri[2], tri[1] + 12, tri[2], tri[0] + 12, tri[2], tri[1] + 12, tri[2]]
                for s, p in enumerate(arp):
                    N(GTR, tb + s * e8, e8 * 2, p, 58)
            elif kind == "full":
                for s, up in ((0, 0), (2, 1), (3, 0), (5, 1), (6, 0), (7, 1)):
                    strum = tri + [tri[0] + 12]
                    for k, p in enumerate(strum[::-1] if up else strum):
                        N(GTR, tb + s * e8 + k * 0.012, e8 * 1.5, p, 66 if not up else 50)
                for p in tri:
                    N(STR, tb, bar, p, 64)
            if kind in ("soft", "pad"):
                for p in tri:
                    N(PAD, tb, bar, p - 12 if p - 12 >= 48 else p, 50)
            if kind != "soft":
                drums(tb, 1.0 if kind == "full" else 0.75, fill=(b == bars - 1 and kind == "full"))

    sections = [("intro", 4), ("verse1", 8), ("chorus1", 8), ("verse2", 8), ("chorus2", 8),
                ("bridge", 4), ("chorus3", 8), ("outro", 4)]
    t = 0.5
    marks = []
    for name, bars in sections:
        marks.append((name, t, t + bars * bar))
        shift = 2 if (name in ("chorus3", "outro") and moving) else 0
        if name == "intro":
            bowl(t, shift)
            birds(t, bars * bar, 5)
            backing(t, bars, shift, "soft")
            sparkle(t, bars, shift, 50, False)
            melody(hook, t, COLOR, 55, 72, shift, inst["color"][3])
        elif name.startswith("verse"):
            backing(t, bars, shift, "light")
            melody(verse, t, VERSE, vlow, 92, shift, vbend)
            melody(verse, t + 4 * bar, VERSE, vlow, 92, shift, vbend)
            if name == "verse2":
                counter(t, bars, shift, 66)
            harp_gliss(t + bars * bar, shift)
        elif name.startswith("chorus"):
            backing(t, bars, shift, "full")
            if name == "chorus3":
                N(DRUM, t, 2.0, 52 if co else 49, 85)
                for b in range(bars):
                    for p in chord(b, shift)[1]:
                        N(PAD, t + b * bar, bar, p, 58)
            melody(hook, t, HOOK, hlow, 106, shift, hbend)
            melody(hook, t + 4 * bar, HOOK, hlow, 106, shift, hbend)
            if name != "chorus1":
                sparkle(t, bars, shift, 58, True)
                counter(t, bars, shift, 62)
                melody(hook, t + 4 * bar, VERSE, vlow - 12, 72, shift, False, octv=-1 if vlow >= 60 else 0)
            if name == "chorus3":
                melody(hook, t, COLOR, 55, 70, shift, False)
        elif name == "bridge":
            bowl(t, shift, 80)
            backing(t, bars, shift, "soft")
            sparkle(t, bars, shift, 55, False)
            melody(hook[: len(hook) // 2], t, COLOR, 55, 78, shift, inst["color"][3])
            harp_gliss(t + bars * bar, shift)
        elif name == "outro":
            backing(t, bars, shift, "soft")
            sparkle(t, bars, shift, 45, False)
            birds(t, bars * bar + 4, 6)
            melody(hook, t, PIANO, 60, 60, shift, False)
        t += bars * bar
    r, _ = chord(0, 2 if moving else 0)
    shift_end = 2 if moving else 0
    for p in (r + 12, r + 24):
        N(PIANO, t, 5.0, p, 64)
    bowl(t, shift_end, 75)

    programs = {VERSE: inst["lead"][1], HOOK: inst["hook"][1], PIANO: comp1, GTR: comp2, BASS: 32, STR: 48,
                COLOR: inst["color"][1], COUNTER: inst["counter"][1], SPARK: inst["sparkle"][1],
                PAD: inst["pad"][1], BOWL: 14, NATURE: 123, HARP: gliss}
    volumes = {VERSE: 112, HOOK: 127, PIANO: 72, GTR: 60, BASS: 98, STR: 50, COLOR: 92,
               COUNTER: 78, SPARK: 72, PAD: 62, BOWL: 70, NATURE: 50, HARP: 78, DRUM: 88}
    if co:
        programs[TAIKO] = 116
        volumes.update({BASS: 78, STR: 44, PIANO: 80, GTR: 74, TAIKO: 90, DRUM: 92})
    names = {15: "đàn tam thập lục", 107: "đàn tranh", 46: "đàn hạc", 106: "đàn nguyệt", 105: "đàn banjo",
             24: "guitar nylon", 25: "guitar thép", 0: "piano"}
    accomp = (f"{names[comp1].capitalize()}, {names[comp2]}, {names[gliss]} rải, bass, dàn dây, chuông chùa, "
              "phách, mõ, trống chùa, chũm chọe, tiếng chim, tiếng nước" if co else
              "Piano, guitar, bass, dàn dây, đàn hạc, chuông xoay, bộ gõ tay, trống, tiếng sóng, tiếng chim")
    info = dict(style=style, accomp=accomp, main=main, changed=changed, moving=moving, bpm=bpm, mode=mode_name,
                inst=inst, tris=tris, seconds=t + 6, sections=marks, bar=bar)
    return song, programs, volumes, info


ROLE_VN = [("lead", "Đoạn lời", "hạ quái"), ("hook", "Điệp khúc", "thượng quái"),
           ("counter", "Bè phụ", "hỗ quái dưới"), ("sparkle", "Lấp lánh", "hỗ quái trên"),
           ("color", "Dạo đầu & đoạn lắng", "thượng quái biến"), ("pad", "Tiếng nền", "hạ quái biến")]


def song_log(s, lines, info, fn):
    m = info["main"]
    log = []
    mm, ss = divmod(int(info["seconds"]), 60)
    log += [f"## Bài {s}: {m['name']}", "", "```", draw(lines), "```", "",
        f"- Quẻ chủ: **{m['name']}** (số {m['num']}), {TRI_IMAGE[m['upper']]} trên {TRI_IMAGE[m['lower']]} dưới",
        f"- Hào động: {', '.join(str(i + 1) for i in info['moving']) or 'không'}"
        + (f" → quẻ biến **{info['changed']['name']}**; điệp khúc cuối nâng lên một cung"
           if info["moving"] else " (quẻ tĩnh, quẻ biến trùng quẻ chủ)"),
        f"- Điệu: {info['mode']} · {info['bpm']} nhịp/phút · dài {mm}:{ss:02d}", "",
        "| Vai | Quái | Nhạc cụ |", "|---|---|---|"]
    for role, vn, src in ROLE_VN:
        name, _, _, _, from_tri = info["inst"][role]
        q = info["tris"][role]
        note = f" → trùng nên lấy của {from_tri}" if from_tri != q else ""
        log.append(f"| {vn} | {src}: {q} ({TRI_IMAGE[q]}){note} | {name} |")
    log += [f"| Đệm | luôn có | {info.get('accomp', '')} |", "",
        "- Cấu trúc: dạo đầu · lời · điệp khúc · lời (thêm bè phụ) · điệp khúc (thêm lấp lánh)"
        " · lắng · điệp khúc cuối · kết",
        f"- Tệp: `{fn}`", ""]
    return log


def make(lines, seed, path, style="hoa_tau"):
    song, programs, volumes, info = compose(lines, seed, style)
    render(song, programs, volumes, seed, path)
    return info


def main():
    if len(sys.argv) > 2 and sys.argv[1] == "--tu":
        d = os.path.dirname(os.path.abspath(sys.argv[2]))
        md = open(os.path.join(d, "que.md")).read()
        head = md[:md.index("## Bài 1")]
        log = [head.rstrip("\n"), ""]
        for s, song in enumerate(json.load(open(sys.argv[2]))["songs"], 1):
            info = make(song["lines"], song["seed"], os.path.join(d, song["file"]))
            log += song_log(s, song["lines"], info, song["file"])
            print(f"Dựng lại bài {s}: {song['file']}")
        open(os.path.join(d, "que.md"), "w").write("\n".join(log))
        return
    now = datetime.datetime.now()
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
        os.path.dirname(os.path.abspath(__file__)), now.strftime("%Y-%m-%d_%H%M") + "_hoa_tau")
    os.makedirs(out, exist_ok=True)

    lines, _ = cast()
    m, _, mv = read_cast(lines)
    n_songs = len(mv) if mv else 1
    record = {"time": now.isoformat(timespec="minutes"), "count_lines": lines, "songs": []}
    log = [f"# Gieo quẻ làm nhạc · hòa tấu · {now:%d/%m/%Y %H:%M}", "", "## Quẻ định số bài", "",
           f"**{m['name']}** (quẻ số {m['num']}): {TRI_IMAGE[m['upper']]} trên, {TRI_IMAGE[m['lower']]} dưới",
           "", "```", draw(lines), "```", "",
           f"Số hào động: {len(mv)} → **{n_songs} bài**" + (" (quẻ tĩnh thì làm một bài)" if not mv else ""), ""]
    for s in range(1, n_songs + 1):
        lines, _ = cast()
        seed = secrets.randbits(63)
        m0, _, _ = read_cast(lines)
        fn = f"bai_{s}_{slug(m0['name'])}.mp3"
        info = make(lines, seed, os.path.join(out, fn))
        m = info["main"]
        record["songs"].append({"lines": lines, "seed": seed, "file": fn})
        log += song_log(s, lines, info, fn)
        print(f"Bài {s}: {m['name']} → {fn}")
    with open(os.path.join(out, "que.json"), "w") as f:
        json.dump(record, f, ensure_ascii=False, indent=1)
    with open(os.path.join(out, "que.md"), "w") as f:
        f.write("\n".join(log))
    print("\n".join(log))


if __name__ == "__main__":
    main()

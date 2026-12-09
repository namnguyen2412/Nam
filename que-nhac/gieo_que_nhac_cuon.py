#!/usr/bin/env python3
"""Gieo quẻ làm nhạc "cuốn": câu điệp khúc ngắn lặp lại, nhịp đều, có hợp âm.

Vẫn giữ tinh thần cũ: âm vực thấp, nước làm nền, câu kết đi xuống như lúa chín
cúi đầu. Khác bản trước ở chỗ giai điệu không trôi tự do mà có ĐIỆP KHÚC
lặp lại để dễ nhớ.

Quẻ định gì:
- Quẻ đầu: số bài = số hào động (quẻ tĩnh thì 1 bài).
- Mỗi bài một quẻ:
    hạ quái     -> điệu (dương: Bắc, ngũ cung trưởng / âm: Ai, ngũ cung thứ) và gốc âm
    thượng quái -> nhạc cụ hát điệp khúc
    6 hào       -> nhịp câu điệp khúc theo khuôn 3-3-2 (hào dương: nốt ngân, hào âm: hai nốt nảy)
    quẻ biến    -> nhịp và giai điệu đoạn lời
    hào động    -> điệp khúc cuối nâng giọng lên một cung
    số hào dương -> tốc độ

Chạy: python3 gieo_que_nhac_cuon.py [thư_mục_ra]
Dựng lại từ quẻ cũ: python3 gieo_que_nhac_cuon.py --tu <thư_mục>/que.json
"""
import datetime
import json
import os
import secrets
import sys

import numpy as np

from gieo_que_lam_nhac import (SR, TRI_IMAGE, cast, read_cast, draw, slug, write_mp3,
                               env_ar, pluck, bell, drum, lowpass, spectral, water, reverb, place)

MAJOR = ("Bắc (ngũ cung trưởng)", [0, 2, 4, 7, 9], [(0, "M"), (7, "M"), (9, "m"), (5, "M")])
MINOR = ("Ai (ngũ cung thứ)", [0, 3, 5, 7, 10], [(0, "m"), (8, "M"), (3, "M"), (10, "M")])
LOWER = {  # hạ quái -> (điệu, gốc so với A1 = 55 Hz)
    "Càn": (MAJOR, 5), "Đoài": (MAJOR, 7), "Ly": (MAJOR, 3), "Chấn": (MAJOR, 0),
    "Tốn": (MINOR, 8), "Khảm": (MINOR, 5), "Cấn": (MINOR, 2), "Khôn": (MINOR, 0),
}
LEAD = {
    "Càn": "sáo trúc + chuông", "Đoài": "sáo trúc", "Ly": "đàn tranh sáng",
    "Chấn": "đàn tranh + trống", "Tốn": "sáo trúc", "Khảm": "đàn tranh",
    "Cấn": "đàn bầu (dây trầm)", "Khôn": "sáo trúc trầm",
}


# ------------------------------------------------------------- nhạc cụ
def flute(freq, dur, amp, breath):
    n = int((dur + 0.25) * SR)
    t = np.arange(n) / SR
    vib = 0.004 * np.sin(2 * np.pi * 5.2 * t) * np.clip((t - 0.25) / 0.3, 0, 1)
    ph = 2 * np.pi * np.cumsum(freq * (1 + vib)) / SR
    b = breath[:n] if len(breath) >= n else np.resize(breath, n)
    out = np.sin(ph) + 0.22 * np.sin(2 * ph) + 0.06 * np.sin(3 * ph) + 0.12 * b
    e = np.ones(n)
    a = int(0.035 * SR)
    e[:a] = np.linspace(0, 1, a)
    rel = int(0.25 * SR)
    e[-rel:] *= np.linspace(1, 0, rel)
    e *= 1 - 0.15 * np.clip(t / max(dur, 0.1), 0, 1)
    return amp * out * e


def dan_bau(freq, dur, amp):
    """Dây trầm có luyến: trượt từ dưới lên, rung mạnh ở đuôi nốt."""
    n = int((dur + 0.4) * SR)
    t = np.arange(n) / SR
    semis = -1.0 * np.exp(-t / 0.08) + 0.35 * np.sin(2 * np.pi * 5.5 * t) * np.clip((t - 0.2) / 0.3, 0, 1)
    ph = 2 * np.pi * np.cumsum(freq * 2 ** (semis / 12)) / SR
    out = np.sin(ph) + 0.3 * np.sin(2 * ph) + 0.1 * np.sin(3 * ph)
    return amp * out * np.exp(-t * 0.9) * env_ar(n, 0.01, 0.3)


def bass(freq, dur, amp):
    n = int((dur + 0.15) * SR)
    t = np.arange(n) / SR
    ph = 2 * np.pi * freq * t
    out = np.sin(ph) + 0.35 * np.sin(2 * ph) * np.exp(-t * 6)
    return amp * out * np.exp(-t * 1.6) * env_ar(n, 0.006, 0.12)


def pad(freqs, dur, amp):
    n = int(dur * SR)
    t = np.arange(n) / SR
    out = sum(np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * f * 1.004 * t + 1) for f in freqs)
    return amp * out / len(freqs) * env_ar(n, min(0.8, dur / 3), min(1.0, dur / 3))


def shaker(amp, rng):
    n = int(0.07 * SR)
    x = rng.standard_normal(n)
    x = spectral(x, lambda f: (f > 5000).astype(float))
    return amp * x * np.exp(-np.arange(n) / SR * 60)


def rim(amp, rng):
    n = int(0.06 * SR)
    t = np.arange(n) / SR
    x = np.sin(2 * np.pi * 1700 * t) * 0.6 + rng.standard_normal(n) * 0.4
    return amp * x * np.exp(-t * 90)


# ------------------------------------------------------------- giai điệu
def rhythm(bits):
    """6 hào -> 2 ô nhịp (16 móc đơn), khuôn 3-3-2 mỗi ô nhịp."""
    cells = [3, 3, 2, 3, 3, 2]
    ev, pos = [], 0
    for b, ln in zip(bits, cells):
        if b:
            ev.append((pos, ln))
        else:
            ev.append((pos, 1))
            ev.append((pos + 1, ln - 1))
        pos += ln
    return ev


def motif(ev, rng, start, end):
    """Vươn lên tới đỉnh ở khoảng 1/3 câu (lúa lớn lên) rồi cúi dần về 'end'."""
    N = len(ev)
    peak = start + int(rng.integers(2, 4))
    top = max(1, N // 3)
    degs = []
    for j in range(N - 1):
        target = start + (peak - start) * j / top if j <= top else \
            peak - (peak - end - 1) * (j - top) / max(1, N - 2 - top)
        d = int(round(target + rng.choice([-1, 0, 0, 1])))
        if degs and abs(d - degs[-1]) > 2:
            d = degs[-1] + int(np.sign(d - degs[-1])) * 2
        degs.append(d)
    if N >= 2:
        degs[-1] = max(degs[-1], end + 1)  # nốt áp chót cao hơn để câu "cúi" xuống
    degs.append(end)
    return list(zip(ev, degs))


def phrase4(ev, rng, home):
    """Câu 4 ô nhịp: hỏi (kết lơ lửng) rồi đáp (kết về gốc, đi xuống)."""
    a = motif(ev, rng, home + 2, home + 1)
    b = [(e, d) for e, d in a[:-2]] + [(a[-2][0], home + 1), (a[-1][0], home)]
    return [((s, l), d, 0) for (s, l), d in a] + [((s, l), d, 16) for (s, l), d in b]


# ------------------------------------------------------------- sáng tác
def compose(lines, seed):
    rng = np.random.default_rng(seed)
    main, changed, moving = read_cast(lines)
    (mode_name, scale, chords), root_off = LOWER[main["lower"]]
    yang = sum(main["bits"])
    bpm = 80 + 3 * yang
    e8 = 60 / bpm / 2            # độ dài một móc đơn
    bar = 8 * e8
    up = main["upper"]

    hook_ev = rhythm(main["bits"])
    verse_bits = changed["bits"] if moving else main["bits"][::-1]
    verse_ev = rhythm(verse_bits)
    hook = phrase4(hook_ev, rng, 7)     # điệp khúc ở bậc 7 (quãng tám trên gốc)
    verse = phrase4(verse_ev, rng, 5)   # đoạn lời thấp hơn
    # điệp khúc lần 2 trong mỗi lượt: giữ nguyên câu, chỉ đổi đuôi lần đầu cho tò mò
    sections = [("intro", 4), ("verse", 8), ("chorus", 8), ("verse", 8), ("chorus", 8),
                ("bridge", 4), ("chorus_up", 8), ("outro", 4)]
    total_bars = sum(b for _, b in sections)
    total = total_bars * bar + 6
    n = int(total * SR)
    L, R = np.zeros(n), np.zeros(n)
    breath = lowpass(rng.standard_normal(SR * 4), 1800)

    def put(sig, start, pan=0.0):
        place(L, sig * np.sqrt(0.5 * (1 - pan)), start)
        place(R, sig * np.sqrt(0.5 * (1 + pan)), start)

    def hz(deg, shift):
        o, i = divmod(deg, 5)
        return 55 * 2 ** ((root_off + shift + 12 * (o + 2) + scale[i]) / 12)

    def chord_hz(ci, shift, octv):
        r, q = chords[ci % 4]
        third = 4 if q == "M" else 3
        base = 55 * 2 ** ((root_off + shift + r) / 12) * 2 ** octv
        return [base, base * 2 ** (third / 12), base * 2 ** (7 / 12)]

    def lead(freq, dur, amp, t0, pan=-0.1):
        if up in ("Đoài", "Tốn", "Khôn", "Càn"):
            put(flute(freq * (0.5 if up == "Khôn" else 1), dur, amp * 0.9, breath), t0, pan)
        elif up == "Cấn":
            put(dan_bau(freq / 2, dur, amp * 1.1), t0, pan)
        else:
            bend = -1 if (mode_name.startswith("Ai") and dur > 2 * e8 and rng.random() < 0.5) else 0
            put(pluck(freq, dur + 1.2, amp * 1.1, 1.6 if up == "Ly" else 1.0, bend, 1.0), t0, pan)

    def play(phr, t0, amp, shift, harmony=False, octv=0):
        for (s, l), d, off in phr:
            f = hz(d, shift) * 2 ** octv
            lead(f, l * e8, amp, t0 + (s + off) * e8)
            if harmony:
                put(pluck(hz(d - 2, shift) * 2 ** octv, l * e8 + 0.8, amp * 0.35, 1.0), t0 + (s + off) * e8, 0.35)

    def backing(t0, bars, shift, level, drums):
        for b in range(bars):
            tb = t0 + b * bar
            ch = chord_hz(b, shift, 0)
            put(pad([f * 2 for f in ch], bar + 0.6, 0.05 * level), tb, 0.0)
            for s, mult in ((0, 1.0), (3, 0.8), (6, 0.7)):   # bass theo khuôn 3-3-2
                f = ch[0] if s != 6 else ch[2] / 2 * 1.0
                put(bass(f, 2 * e8, 0.22 * level * mult), tb + s * e8, 0.0)
            if level > 0.5:  # đàn tranh rải hợp âm
                arp = [ch[0] * 4, ch[1] * 4, ch[2] * 4, ch[1] * 4]
                for k in range(8):
                    put(pluck(arp[k % 4], 0.9, 0.035 * level, 0.8), tb + k * e8, 0.45 if k % 2 else -0.4)
            if drums:
                for s in (0, 3, 6):
                    put(drum(0.9, 0.30 * drums), tb + s * e8, 0.0)
                for s in range(8):
                    put(shaker(0.05 * drums * (1.0 if s % 2 else 0.6), rng), tb + s * e8, 0.3)
                put(rim(0.10 * drums, rng), tb + 4 * e8, -0.2)
                if up == "Chấn" and b % 2 == 1:
                    put(drum(1.2, 0.25 * drums), tb + 7 * e8, 0.0)

    t = 3.0
    for name, bars in sections:
        shift = 2 if (name in ("chorus_up", "outro") and moving) else 0
        if name == "intro":
            backing(t, bars, shift, 0.5, 0)
            play(hook, t, 0.10, shift, octv=-1)
        elif name == "verse":
            backing(t, bars, shift, 0.8, 0.6)
            play(verse, t, 0.17, shift)
            play(verse, t + 4 * bar, 0.17, shift)
        elif name.startswith("chorus"):
            lift = name == "chorus_up"
            backing(t, bars, shift, 1.0, 1.0)
            play(hook, t, 0.22, shift, harmony=lift)
            play(hook, t + 4 * bar, 0.22, shift, harmony=True)
            if up == "Càn":
                put(bell(hz(hook[0][1], shift) * 2, 3.0, 0.06), t, 0.4)
        elif name == "bridge":
            backing(t, bars, shift, 0.4, 0)
            play(hook[: len(hook) // 2], t, 0.12, shift, octv=-1)
        elif name == "outro":
            backing(t, bars, shift, 0.5, 0)
            play(hook, t, 0.10, shift, octv=-1)
        t += bars * bar

    wstr = 0.5
    wa, wb = water(n, rng, wstr), water(n, rng, wstr)
    tt = np.arange(n) / SR
    wenv = 0.35 + 0.65 * (np.clip(1 - (tt - 3) / (4 * bar), 0, 1) + np.clip((tt - (t - 4 * bar)) / (4 * bar), 0, 1))
    L += (wa * 0.9 + wb * 0.3) * wenv * 0.5
    R += (wb * 0.9 + wa * 0.3) * wenv * 0.5

    fade = env_ar(n, 2.5, 6)
    L, R = reverb(L * fade, rng, 2.4, 0.25), reverb(R * fade, rng, 2.4, 0.25)
    mix = np.stack([L, R], 1)
    mix /= np.max(np.abs(mix)) + 1e-9
    info = dict(main=main, changed=changed, moving=moving, bpm=bpm, mode=mode_name,
                lead=LEAD[up], seconds=total, bars=total_bars)
    return (mix * 0.89 * 32767).astype(np.int16), info


def main():
    if len(sys.argv) > 2 and sys.argv[1] == "--tu":
        d = os.path.dirname(os.path.abspath(sys.argv[2]))
        data = json.load(open(sys.argv[2]))
        for s, song in enumerate(data["songs"], 1):
            pcm, _ = compose(song["lines"], song["seed"])
            write_mp3(pcm, os.path.join(d, song["file"]))
            print(f"Dựng lại bài {s}: {song['file']}")
        return
    now = datetime.datetime.now()
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
        os.path.dirname(os.path.abspath(__file__)), now.strftime("%Y-%m-%d_%H%M") + "_cuon")
    os.makedirs(out, exist_ok=True)

    lines, _ = cast()
    m, _, mv = read_cast(lines)
    n_songs = len(mv) if mv else 1
    record = {"time": now.isoformat(timespec="minutes"), "count_lines": lines, "songs": []}
    log = [f"# Gieo quẻ làm nhạc cuốn · {now:%d/%m/%Y %H:%M}", "", "## Quẻ định số bài", "",
           f"**{m['name']}** (quẻ số {m['num']}): {TRI_IMAGE[m['upper']]} trên, {TRI_IMAGE[m['lower']]} dưới",
           "", "```", draw(lines), "```", "",
           f"Số hào động: {len(mv)} → **{n_songs} bài**" + (" (quẻ tĩnh thì làm một bài)" if not mv else ""), ""]

    for s in range(1, n_songs + 1):
        lines, _ = cast()
        seed = secrets.randbits(64)
        pcm, info = compose(lines, seed)
        m = info["main"]
        fn = f"bai_{s}_{slug(m['name'])}.mp3"
        write_mp3(pcm, os.path.join(out, fn))
        record["songs"].append({"lines": lines, "seed": seed, "file": fn})
        mm, ss = divmod(int(info["seconds"]), 60)
        log += [f"## Bài {s}: {m['name']}", "", "```", draw(lines), "```", "",
                f"- Quẻ chủ: **{m['name']}** (số {m['num']}), {TRI_IMAGE[m['upper']]} trên {TRI_IMAGE[m['lower']]} dưới",
                f"- Hào động: {', '.join(str(i + 1) for i in info['moving']) or 'không'}"
                + (f" → quẻ biến **{info['changed']['name']}** làm đoạn lời; điệp khúc cuối nâng lên một cung"
                   if info["moving"] else " → đoạn lời dùng quẻ lật ngược"),
                f"- Điệu: {info['mode']} · {info['bpm']} nhịp/phút · nhạc cụ chính: {info['lead']} · dài {mm}:{ss:02d}",
                "- Cấu trúc: dạo đầu · lời · điệp khúc · lời · điệp khúc · lắng · điệp khúc cuối · kết",
                f"- Tệp: `{fn}`", ""]
        print(f"Bài {s}: {m['name']} → {fn}")

    with open(os.path.join(out, "que.json"), "w") as f:
        json.dump(record, f, ensure_ascii=False, indent=1)
    with open(os.path.join(out, "que.md"), "w") as f:
        f.write("\n".join(log))
    print("\n".join(log))


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Gieo quẻ làm nhạc "cuốn" cho cả ban nhạc: piano, sáo trúc, guitar, đàn tranh,
đàn nhị, đàn t'rưng, sáo bè, bass, dàn dây, trống...

Nhạc được soạn thành MIDI rồi phát bằng bộ tiếng nhạc cụ thật (soundfont
FluidR3 GM, qua fluidsynth), sau đó trộn thêm tiếng sóng làm nền.

Quẻ định gì:
- Quẻ đầu: số bài = số hào động (quẻ tĩnh thì 1 bài).
- Mỗi bài một quẻ:
    hạ quái     -> điệu (dương: Bắc, ngũ cung trưởng / âm: Ai, ngũ cung thứ), gốc âm,
                   nhạc cụ hát đoạn lời
    thượng quái -> nhạc cụ hát điệp khúc
    6 hào       -> nhịp điệp khúc theo khuôn 3-3-2 (dương: nốt ngân, âm: hai nốt nảy)
    quẻ biến    -> nhịp và giai điệu đoạn lời
    hào động    -> điệp khúc cuối nâng giọng lên một cung
    số hào dương -> tốc độ
- Câu nào cũng vươn lên rồi cúi xuống ở cuối, như lúa chín cúi đầu.

Cần: fluidsynth, fluid-soundfont-gm, ffmpeg, python: numpy, mido.
Chạy: python3 gieo_que_ban_nhac.py [thư_mục_ra]
Dựng lại từ quẻ cũ: python3 gieo_que_ban_nhac.py --tu <thư_mục>/que.json
"""
import datetime
import json
import os
import secrets
import subprocess
import sys
import tempfile
import wave

import mido
import numpy as np

from gieo_que_lam_nhac import SR, TRI_IMAGE, cast, read_cast, draw, slug, water, env_ar
from gieo_que_nhac_cuon import rhythm, phrase4

SF2 = "/usr/share/sounds/sf2/FluidR3_GM.sf2"

MAJOR = ("Bắc (ngũ cung trưởng)", [0, 2, 4, 7, 9], [(0, "M"), (7, "M"), (9, "m"), (5, "M")])
MINOR = ("Ai (ngũ cung thứ)", [0, 3, 5, 7, 10], [(0, "m"), (8, "M"), (3, "M"), (10, "M")])
YANG_TRI = {"Càn", "Đoài", "Ly", "Chấn"}
ROOT = {"Càn": 5, "Đoài": 7, "Ly": 3, "Chấn": 0, "Tốn": 8, "Khảm": 5, "Cấn": 2, "Khôn": 0}

# quái -> (tên nhạc cụ, chương trình GM, nốt thấp nhất dễ nghe, có luyến láy không)
VOICE = {
    "Càn":  ("Piano", 0, 55, False),
    "Đoài": ("Sáo trúc", 73, 62, False),
    "Ly":   ("Guitar thép", 25, 52, False),
    "Chấn": ("Đàn tranh", 107, 55, True),
    "Tốn":  ("Sáo bè", 75, 62, False),
    "Khảm": ("Đàn nhị", 40, 58, True),
    "Cấn":  ("Guitar nylon", 24, 50, False),
    "Khôn": ("Đàn t'rưng", 12, 55, False),
}
CH_VERSE, CH_HOOK, CH_PIANO, CH_GTR, CH_BASS, CH_STR, CH_COLOR, CH_DRUM = 0, 1, 2, 3, 4, 5, 6, 9
PPQ = 480


class Song:
    def __init__(self, bpm, rng):
        self.ev = []          # (giây, thứ tự, message)
        self.bpm = bpm
        self.rng = rng

    def note(self, ch, t, dur, pitch, vel, bend=False):
        pitch = int(pitch)
        if not 20 <= pitch <= 108:
            return
        j = self.rng.normal(0, 0.008) if ch != CH_DRUM else self.rng.normal(0, 0.004)
        t = max(0.0, t + j)
        vel = int(np.clip(vel + self.rng.normal(0, 5), 1, 127))
        if bend:  # nhấn: bắt đầu thấp nửa cung rồi trượt lên
            for k, v in enumerate([-2048, -1300, -700, -250, 0]):
                self.ev.append((t + k * 0.03 - 0.001, 0, mido.Message("pitchwheel", channel=ch, pitch=v)))
        self.ev.append((t, 1, mido.Message("note_on", channel=ch, note=pitch, velocity=vel)))
        self.ev.append((t + dur, 0, mido.Message("note_off", channel=ch, note=pitch, velocity=0)))

    def write(self, path, programs, volumes):
        mid = mido.MidiFile(ticks_per_beat=PPQ)
        tr = mido.MidiTrack()
        mid.tracks.append(tr)
        tr.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(self.bpm), time=0))
        for ch, prog in programs.items():
            tr.append(mido.Message("program_change", channel=ch, program=prog, time=0))
            tr.append(mido.Message("control_change", channel=ch, control=7, value=volumes.get(ch, 100), time=0))
            tr.append(mido.Message("control_change", channel=ch, control=91, value=60, time=0))
            pan = {CH_VERSE: 50, CH_HOOK: 64, CH_PIANO: 54, CH_GTR: 84, CH_BASS: 64,
                   CH_STR: 74, CH_COLOR: 40}.get(ch, 64)
            tr.append(mido.Message("control_change", channel=ch, control=10, value=pan, time=0))
            if prog in (73, 75, 40, 52, 49):
                tr.append(mido.Message("control_change", channel=ch, control=1, value=35, time=0))
        tr.append(mido.Message("control_change", channel=CH_DRUM, control=7, value=95, time=0))
        tick_s = 60 / self.bpm / PPQ
        last = 0
        for t, _, msg in sorted(self.ev, key=lambda e: (e[0], e[1])):
            tick = int(round(t / tick_s))
            tr.append(msg.copy(time=max(0, tick - last)))
            last = max(last, tick)
        mid.save(path)


def compose(lines, seed):
    rng = np.random.default_rng(seed)
    main, changed, moving = read_cast(lines)
    mode_name, scale, chords = MAJOR if main["lower"] in YANG_TRI else MINOR
    root = 33 + ROOT[main["lower"]]                      # A1 = 33
    yang = sum(main["bits"])
    bpm = 88 + 3 * yang
    e8 = 60 / bpm / 2
    bar = 8 * e8
    vname, vprog, vlow, vbend = VOICE[main["lower"]]
    hname, hprog, hlow, hbend = VOICE[main["upper"]]
    color_tri = changed["upper"] if moving else main["lower"]
    cname, cprog, _, _ = VOICE[color_tri]
    if cprog in (vprog, hprog):
        cname, cprog = ("Dàn hợp xướng", 52)
    ai = mode_name.startswith("Ai")

    hook = phrase4(rhythm(main["bits"]), rng, 7)
    verse = phrase4(rhythm(changed["bits"] if moving else main["bits"][::-1]), rng, 5)
    song = Song(bpm, rng)

    def midi(deg, shift, low):
        o, i = divmod(deg, 5)
        p = root + shift + 12 * (o + 1) + scale[i]
        while p < low:
            p += 12
        return p

    def chord(ci, shift):
        r, q = chords[ci % 4]
        base = root + shift + r
        return base, [base + 24, base + 24 + (4 if q == "M" else 3), base + 24 + 7]

    def melody(phr, t0, ch, low, vel, shift, bend, octv=0, low_cut=None):
        notes = phr
        for (s, l), d, off in notes:
            p = midi(d, shift, low) + 12 * octv
            use_bend = bend and (l >= 2) and (ai or rng.random() < 0.4)
            song.note(ch, t0 + (s + off) * e8, l * e8 * 0.95, p, vel, use_bend)

    def drums(tb, level, fill=False):
        for s in (0, 3, 6):
            song.note(CH_DRUM, tb + s * e8, e8, 36, 95 * level)
        for s in (2, 6):
            song.note(CH_DRUM, tb + s * e8, e8, 37 if level < 0.9 else 38, (70 if level < 0.9 else 85) * level)
        for s in range(8):
            song.note(CH_DRUM, tb + s * e8, e8 / 2, 70 if level < 0.9 else 42, (55 if s % 2 else 40) * level)
        if level >= 0.9:
            song.note(CH_DRUM, tb + 4 * e8, e8, 54, 45)
        if fill:
            for k, p in enumerate((45, 45, 43, 41)):
                song.note(CH_DRUM, tb + (4 + k) * e8, e8, p, 75)

    def backing(t0, bars, shift, kind):
        for b in range(bars):
            tb = t0 + b * bar
            bass_root, tri = chord(b, shift)
            nxt, _ = chord(b + 1, shift)
            # bass theo khuôn 3-3-2
            if kind != "soft":
                for s, p in ((0, bass_root + 12), (3, bass_root + 12), (6, bass_root + 19)):
                    song.note(CH_BASS, tb + s * e8, 2.6 * e8, p, 92)
                if kind == "full":
                    song.note(CH_BASS, tb + 7 * e8, e8 * 0.9, nxt + 12 + (2 if nxt > bass_root else -1), 75)
            # piano
            if kind == "soft":
                song.note(CH_PIANO, tb, bar, bass_root + 12, 55)
                for k, p in enumerate(tri):
                    song.note(CH_PIANO, tb + k * e8, bar - k * e8, p + 12, 48)
            else:
                song.note(CH_PIANO, tb, bar * 0.9, bass_root + 12, 62)
                for s in (0, 3, 6) if kind == "light" else (0, 2, 3, 5, 6):
                    for p in tri:
                        song.note(CH_PIANO, tb + s * e8, e8 * 1.6, p + 12, 58 if kind == "light" else 64)
            # guitar: rải ở đoạn lời, quạt ở điệp khúc
            if kind == "light":
                arp = [tri[0], tri[2], tri[1] + 12, tri[2], tri[0] + 12, tri[2], tri[1] + 12, tri[2]]
                for s, p in enumerate(arp):
                    song.note(CH_GTR, tb + s * e8, e8 * 2, p, 60)
            elif kind == "full":
                for s, up in ((0, 0), (2, 1), (3, 0), (5, 1), (6, 0), (7, 1)):
                    strum = tri + [tri[0] + 12]
                    for k, p in enumerate(strum[::-1] if up else strum):
                        song.note(CH_GTR, tb + s * e8 + k * 0.012, e8 * 1.5, p, 70 if not up else 55)
                for p in tri:
                    song.note(CH_STR, tb, bar, p, 70)
            if kind != "soft":
                drums(tb, 1.0 if kind == "full" else 0.7, fill=(b == bars - 1 and kind == "full"))

    sections = [("intro", 4), ("verse", 8), ("chorus", 8), ("verse", 8), ("chorus", 8),
                ("bridge", 4), ("chorus_up", 8), ("outro", 4)]
    t = 0.5
    for name, bars in sections:
        shift = 2 if (name in ("chorus_up", "outro") and moving) else 0
        if name == "intro":
            backing(t, bars, shift, "soft")
            melody(hook, t, CH_COLOR, 55, 70, shift, False)
        elif name == "verse":
            backing(t, bars, shift, "light")
            melody(verse, t, CH_VERSE, vlow, 92, shift, vbend)
            melody(verse, t + 4 * bar, CH_VERSE, vlow, 92, shift, vbend)
        elif name.startswith("chorus"):
            backing(t, bars, shift, "full")
            melody(hook, t, CH_HOOK, hlow, 105, shift, hbend)
            melody(hook, t + 4 * bar, CH_HOOK, hlow, 105, shift, hbend)
            # lần sau: nhạc cụ đoạn lời đánh đôi điệp khúc, thấp hơn một quãng tám
            if name == "chorus_up" or t > 20 * bar:
                melody(hook, t + 4 * bar, CH_VERSE, vlow - 12, 75, shift, False, octv=-1 if vlow >= 60 else 0)
            if name == "chorus_up":
                melody(hook, t, CH_COLOR, 55, 72, shift, False)
        elif name == "bridge":
            backing(t, bars, shift, "soft")
            melody(hook[: len(hook) // 2], t, CH_VERSE, vlow, 80, shift, vbend)
        elif name == "outro":
            backing(t, bars, shift, "soft")
            melody(hook, t, CH_PIANO, 60, 62, shift, False)
        t += bars * bar
    r, _ = chord(0, 2 if moving else 0)
    song.note(CH_PIANO, t, 4.0, r + 12, 70)
    song.note(CH_PIANO, t, 4.0, r + 24, 60)
    song.note(CH_STR, t, 4.0, r + 24, 50)

    programs = {CH_VERSE: vprog, CH_HOOK: hprog, CH_PIANO: 0, CH_GTR: 24 if 24 not in (vprog, hprog) else 25,
                CH_BASS: 32, CH_STR: 49, CH_COLOR: cprog}
    volumes = {CH_VERSE: 112, CH_HOOK: 127, CH_PIANO: 74, CH_GTR: 62, CH_BASS: 100, CH_STR: 52, CH_COLOR: 85}
    info = dict(main=main, changed=changed, moving=moving, bpm=bpm, mode=mode_name,
                verse_inst=vname, hook_inst=hname, color_inst=cname, seconds=t + 5)
    return song, programs, volumes, info


def render(song, programs, volumes, seed, path):
    with tempfile.TemporaryDirectory() as d:
        mid, wav = os.path.join(d, "s.mid"), os.path.join(d, "s.wav")
        song.write(mid, programs, volumes)
        subprocess.run(["fluidsynth", "-ni", "-q", "-g", "0.5", "-r", str(SR), "-F", wav,
                        "-o", "synth.reverb.room-size=0.7", "-o", "synth.reverb.level=0.6",
                        "-o", "synth.chorus.active=1", SF2, mid],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        with wave.open(wav) as w:
            x = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, 2).astype(float) / 32768
    n = len(x)
    rng = np.random.default_rng(seed + 1)
    tt = np.arange(n) / SR
    span = 10.0
    wenv = 0.25 + 0.75 * (np.clip(1 - tt / span, 0, 1) + np.clip((tt - (tt[-1] - span)) / span, 0, 1))
    wa, wb = water(n, rng, 0.35), water(n, rng, 0.35)
    peak = np.max(np.abs(x)) + 1e-9
    x = x / peak
    x[:, 0] += (wa * 0.9 + wb * 0.3) * wenv * 0.45
    x[:, 1] += (wb * 0.9 + wa * 0.3) * wenv * 0.45
    x *= env_ar(n, 0.3, 3.0)[:, None]
    x /= np.max(np.abs(x)) + 1e-9
    pcm = (x * 0.89 * 32767).astype(np.int16)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "s16le", "-ar", str(SR), "-ac", "2", "-i", "-",
                    "-af", "loudnorm=I=-14:TP=-1.2", "-ar", str(SR), "-c:a", "libmp3lame", "-b:a", "224k", path],
                   input=pcm.tobytes(), check=True)


def make(lines, seed, path):
    song, programs, volumes, info = compose(lines, seed)
    render(song, programs, volumes, seed, path)
    return info


def main():
    if len(sys.argv) > 2 and sys.argv[1] == "--tu":
        d = os.path.dirname(os.path.abspath(sys.argv[2]))
        for s, song in enumerate(json.load(open(sys.argv[2]))["songs"], 1):
            make(song["lines"], song["seed"], os.path.join(d, song["file"]))
            print(f"Dựng lại bài {s}: {song['file']}")
        return
    now = datetime.datetime.now()
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
        os.path.dirname(os.path.abspath(__file__)), now.strftime("%Y-%m-%d_%H%M") + "_ban_nhac")
    os.makedirs(out, exist_ok=True)

    lines, _ = cast()
    m, _, mv = read_cast(lines)
    n_songs = len(mv) if mv else 1
    record = {"time": now.isoformat(timespec="minutes"), "count_lines": lines, "songs": []}
    log = [f"# Gieo quẻ làm nhạc · ban nhạc · {now:%d/%m/%Y %H:%M}", "", "## Quẻ định số bài", "",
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
        mm, ss = divmod(int(info["seconds"]), 60)
        log += [f"## Bài {s}: {m['name']}", "", "```", draw(lines), "```", "",
                f"- Quẻ chủ: **{m['name']}** (số {m['num']}), {TRI_IMAGE[m['upper']]} trên {TRI_IMAGE[m['lower']]} dưới",
                f"- Hào động: {', '.join(str(i + 1) for i in info['moving']) or 'không'}"
                + (f" → quẻ biến **{info['changed']['name']}** làm đoạn lời; điệp khúc cuối nâng lên một cung"
                   if info["moving"] else " → đoạn lời dùng quẻ lật ngược"),
                f"- Điệu: {info['mode']} · {info['bpm']} nhịp/phút · dài {mm}:{ss:02d}",
                f"- Đoạn lời: **{info['verse_inst']}** · Điệp khúc: **{info['hook_inst']}**"
                f" · Màu thêm: **{info['color_inst']}**",
                "- Đệm: piano, guitar, bass, dàn dây, trống, tiếng sóng",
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

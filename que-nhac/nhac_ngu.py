#!/usr/bin/env python3
"""Nhạc ngủ dài (thư giãn, dễ ngủ) theo quẻ, nhạc cụ xưa, không trống.

Quẻ quyết định:
    độ dài     -> 60 phút, thêm 10 phút cho mỗi hào động (biến càng nhiều, đêm càng dài)
    nhịp       -> 48 + 2 × số hào dương (chậm như hơi thở lúc ngủ)
    điệu       -> Bắc (hạ quái dương) hoặc Ai (hạ quái âm), giữ nguyên một chủ âm suốt bài
    nhạc cụ    -> 6 quái như bản cổ phong; mỗi "khúc" (~3 phút) một nhạc cụ hát
    giai điệu  -> các câu sinh từ quẻ chính, quẻ biến, hỗ quẻ, quẻ đảo, quẻ ngược,
                  hát chậm gấp đôi, nghỉ dài giữa các câu
Bài thưa dần, nhỏ dần: 1/3 cuối gần như chỉ còn nền ngân, chuông chùa và tiếng nước.

Chạy: python3 nhac_ngu.py [thư_mục_ra]                (gieo quẻ mới, làm nhạc và video)
      python3 nhac_ngu.py --tu <thư_mục>/que.json      (làm lại từ quẻ đã gieo)
      thêm --khong-video để chỉ làm nhạc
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

import gieo_que_hoa_tau as H
from gieo_que_lam_nhac import cast, read_cast, draw, slug, water, SR
from gieo_que_nhac_cuon import rhythm, phrase4
from gieo_que_ban_nhac import MAJOR, MINOR, YANG_TRI, ROOT, SF2

LEAD = H.VERSE


def compose_ngu(lines, seed):
    rng = np.random.default_rng(seed)
    main, changed, moving = read_cast(lines)
    mode_name, scale, chords = MAJOR if main["lower"] in YANG_TRI else MINOR
    root = 33 + ROOT[main["lower"]]
    yang = sum(main["bits"])
    bpm = 48 + 2 * yang
    e8 = 60 / bpm / 2
    bar = 8 * e8
    minutes = 60 + 10 * len(moving)
    total = minutes * 60.0

    tris = H.six_trigrams(main, changed)
    used = {14, 123, 15, 107}
    inst = {r: H.pick(tris[r], r, used, H.FAMILY_CO)
            for r in ("hook", "lead", "counter", "sparkle", "color", "pad")}
    singers = [inst[r] for r in ("lead", "hook", "color", "counter")]
    # chỉ lấy những nhạc cụ ngân mềm để hát; kèn bầu (111) to quá cho giờ ngủ
    singers = [s for s in singers if s[1] != 111] or singers

    b = main["bits"]
    bits_list = [b, changed["bits"], b[1:4] + b[2:5], [1 - x for x in b], b[::-1],
                 [1 - x for x in changed["bits"]]]
    phrases = [phrase4(rhythm(bb), rng, 5 + (k % 2) * 2) for k, bb in enumerate(bits_list)]

    song = H.Band(bpm, rng)
    N = song.note

    def midi(deg, low):
        o, i = divmod(deg, 5)
        p = root + 12 * (o + 1) + scale[i]
        while p < low:
            p += 12
        return p

    def penta(lo, hi):
        return [p for p in range(lo, hi + 1) if (p - root) % 12 in scale]

    def chord(ci):
        r, q = chords[ci % 4]
        base = root + r
        return base, [base + 24, base + 24 + (4 if q == "M" else 3), base + 24 + 7]

    def level(t):           # mức dày/to theo thời gian: thưa dần, nhỏ dần
        x = t / total
        return float(np.clip(1.0 - 0.75 * max(0.0, (x - 0.35) / 0.65) ** 1.2, 0.2, 1.0))

    movement_bars = 16
    t = 1.0
    k = 0
    marks = []
    while t < total - 4 * bar:
        lv = level(t)
        m_bars = movement_bars
        singer = singers[k % len(singers)]
        phr = phrases[k % len(phrases)]
        marks.append((f"khuc{k + 1}", t, t + m_bars * bar))
        for bb in range(m_bars):
            tb = t + bb * bar
            ci = bb // 2                       # đổi hợp âm mỗi 2 ô nhịp
            r, tri = chord(ci)
            if bb % 2 == 0:                    # nền ngân
                for p in tri:
                    N(H.PAD, tb, 2 * bar, p - 12 if p - 12 >= 48 else p, int(46 * lv + 6))
                N(H.BASS, tb, 2 * bar, r + 12, int(40 * lv + 8))
                if rng.random() < 0.5:
                    for p in tri[:2]:
                        N(H.STR, tb + bar * 0.5, 1.5 * bar, p, int(36 * lv + 6))
            # đàn tranh / tam thập lục rải thưa: 3 nốt mỗi ô nhịp, xác suất giảm dần
            if rng.random() < 0.85 * lv:
                arp = [tri[0], tri[2], tri[1] + 12]
                for j, p in enumerate(arp):
                    if rng.random() < 0.85:
                        N(H.PIANO if k % 2 == 0 else H.GTR, tb + j * 2.5 * e8 + rng.uniform(0, 0.04),
                          3 * e8, p, int((34 + 10 * rng.random()) * lv + 10))
            if bb % 8 == 0:
                N(H.BOWL, tb, 8.0, root + 36, int(52 * lv + 12))
            if rng.random() < 0.6 * lv:
                notes = penta(inst["sparkle"][2] + 5, inst["sparkle"][2] + 22)
                N(H.SPARK, tb + rng.uniform(0, bar), 2.0, int(rng.choice(notes)), int(38 * lv + 6))
        ch_sing = LEAD if k % 2 == 0 else H.HOOK      # đổi nhạc cụ hát cho khúc này
        song.ev.append((t + 0.5, 0, mido.Message("program_change", channel=ch_sing, program=singer[1])))
        # câu hát: chậm gấp đôi (mỗi câu 8 ô nhịp), hát 1 lần, có khi lặp ở quãng tám dưới
        if rng.random() < 0.35 + 0.65 * lv:
            low = max(singer[2], 55)
            start = t + 2 * bar
            for (s, l), d, off in phr:
                p = midi(d, low)
                if p > 84:
                    p -= 12
                N(LEAD if k % 2 == 0 else H.HOOK, start + (s + off) * 2 * e8, l * 2 * e8 * 0.97, p,
                  int(70 * lv + 12), singer[3] and l >= 2 and rng.random() < 0.5)
            if lv > 0.6 and rng.random() < 0.5:   # bè đáp nhẹ bằng nhạc cụ khác
                other = singers[(k + 1) % len(singers)]
                for (s, l), d, off in phr[len(phr) // 2:]:
                    N(H.COUNTER, start + 8 * bar + (s + off - 16) * 2 * e8, l * 2 * e8 * 0.97,
                      midi(d, max(other[2], 52)) - 12 if midi(d, max(other[2], 52)) > 72 else midi(d, max(other[2], 52)),
                      int(52 * lv + 8), False)
        if rng.random() < 0.15 * lv:
            for _ in range(2):
                N(H.NATURE, t + rng.uniform(0, m_bars * bar), rng.uniform(0.3, 0.8), int(rng.integers(72, 82)), 30)
        t += m_bars * bar
        k += 1
    r, tri = chord(0)
    for p in (r + 12, r + 24) + tuple(tri):
        N(H.PAD, t, 4 * bar, p, 30)
    N(H.BOWL, t, 10.0, root + 36, 40)
    end = t + 4 * bar

    # nhạc cụ hát đổi theo từng khúc: mỗi khúc chẵn dùng kênh LEAD, khúc lẻ kênh HOOK
    programs = {LEAD: singers[0][1], H.HOOK: singers[1 % len(singers)][1], H.PIANO: 107, H.GTR: 15,
                H.BASS: 32, H.STR: 49, H.COUNTER: singers[min(2, len(singers) - 1)][1],
                H.SPARK: inst["sparkle"][1] if inst["sparkle"][1] not in (115,) else 14,
                H.PAD: inst["pad"][1], H.BOWL: 14, H.NATURE: 123}
    volumes = {LEAD: 100, H.HOOK: 100, H.PIANO: 78, H.GTR: 74, H.BASS: 60, H.STR: 46, H.COUNTER: 70,
               H.SPARK: 60, H.PAD: 70, H.BOWL: 72, H.NATURE: 36}
    info = dict(style="ngu", main=main, changed=changed, moving=moving, bpm=bpm, mode=mode_name,
                inst=inst, tris=tris, seconds=end + 8, sections=marks, bar=bar, minutes=minutes,
                singers=[s[0] for s in singers],
                accomp="Đàn tranh, đàn tam thập lục rải thưa, nền ngân, dây trầm, chuông chùa, tiếng nước")
    return song, programs, volumes, info


def render_long(song, programs, volumes, seed, path):
    """Như render() nhưng xử lý từng đoạn 60 giây để bài dài cả tiếng không tràn bộ nhớ."""
    with tempfile.TemporaryDirectory() as d:
        mid, wav = os.path.join(d, "s.mid"), os.path.join(d, "s.wav")
        song.write(mid, programs, volumes)
        subprocess.run(["fluidsynth", "-ni", "-q", "-g", "0.5", "-r", str(SR), "-F", wav,
                        "-o", "synth.reverb.room-size=0.85", "-o", "synth.reverb.level=0.75",
                        "-o", "synth.chorus.active=1", SF2, mid],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        w = wave.open(wav)
        n = w.getnframes()
        # đỉnh của cả bài, để chuẩn hóa đều
        peak, CH = 1e-9, SR * 60
        for i in range(0, n, CH):
            x = np.frombuffer(w.readframes(CH), np.int16)
            peak = max(peak, np.abs(x).max() / 32768)
        w.rewind()
        rng = np.random.default_rng(seed + 1)
        ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "s16le", "-ar", str(SR), "-ac", "2", "-i", "-",
                               "-af", "loudnorm=I=-20:TP=-2", "-ar", str(SR), "-c:a", "libmp3lame", "-b:a", "192k",
                               path], stdin=subprocess.PIPE)
        XF = SR * 2
        prev_tail = None
        pos = 0
        fade_in, fade_out = SR * 4, SR * 90
        while pos < n:
            x = np.frombuffer(w.readframes(CH), np.int16).reshape(-1, 2).astype(np.float32) / 32768 / peak
            m = len(x)
            wa = water(m + XF, rng, 0.35).astype(np.float32)
            wb = water(m + XF, rng, 0.35).astype(np.float32)
            wat = np.stack([wa * 0.9 + wb * 0.3, wb * 0.9 + wa * 0.3], 1)
            if prev_tail is not None:   # nối tiếng nước giữa các đoạn
                ramp = np.linspace(0, 1, XF, dtype=np.float32)[:, None]
                wat[:XF] = prev_tail * (1 - ramp) + wat[:XF] * ramp
            prev_tail = wat[m:m + XF].copy()
            x = x * 0.55 + wat[:m] * 0.30
            idx = np.arange(pos, pos + m)
            g = np.minimum(1.0, np.minimum(idx / fade_in, (n - idx) / fade_out)).astype(np.float32)
            x *= np.clip(g, 0, 1)[:, None]
            ff.stdin.write((np.clip(x, -1, 1) * 0.89 * 32767).astype(np.int16).tobytes())
            pos += m
        ff.stdin.close()
        ff.wait()
        w.close()


def make(lines, seed, path):
    song, programs, volumes, info = compose_ngu(lines, seed)
    render_long(song, programs, volumes, seed, path)
    return info


def song_log(s, lines, info, fn):
    m, c = info["main"], info["changed"]
    out = [f"## Bài {s}: {m['name']} (quẻ {m['num']}) · nhạc ngủ {info['minutes']} phút", "",
           "```", draw(lines), "```", "",
           f"- Quẻ chính: {m['name']} · quẻ biến: {c['name']}" if info["moving"] else f"- Quẻ chính: {m['name']} (không hào động)",
           f"- Điệu: {info['mode']} · {info['bpm']} nhịp/phút · dài {info['minutes']} phút "
           f"(60 phút + 10 phút × {len(info['moving'])} hào động)",
           f"- Nhạc cụ hát lần lượt từng khúc: {', '.join(info['singers'])}",
           f"- Nền: {info['accomp']}", f"- Tệp: `{fn}`", ""]
    return out


def thumbs_mota(qjson):
    """Thumbnail cổ phong và tiêu đề, mô tả 7 thứ tiếng cho các bài nhạc ngủ."""
    import lam_lo as LL
    from ten_que_da_ngu import titles_descs_ngu
    from ten_que_en import EN
    out = os.path.dirname(os.path.abspath(qjson))
    rec = json.load(open(qjson))
    date = rec["time"][8:10] + "/" + rec["time"][5:7] + "/" + rec["time"][:4]
    md = [f"# Nhạc ngủ NANVAU · tiêu đề và mô tả YouTube · {date}", "",
          "Dán bản tiếng Anh làm tiêu đề, mô tả chính; các thứ tiếng khác dán ở YouTube Studio → video →"
          " Phụ đề (Subtitles) → Thêm ngôn ngữ → Tiêu đề và mô tả.", ""]
    for song in rec["songs"]:
        _, _, _, info = compose_ngu(song["lines"], song["seed"])
        m = info["main"]
        h = f"{info['minutes'] // 60}H{info['minutes'] % 60:02d}" if info["minutes"] % 60 else f"{info['minutes'] // 60}H"
        LL.thumbnail_co(info, os.path.join(out, song["file"].replace(".mp3", "_thumbnail.jpg")),
                        sub=f"DEEP SLEEP MUSIC · {h} · I CHING HEXAGRAM {m['num']}")
        md += [f"## {song['file']}", ""]
        for lang, ti, de in titles_descs_ngu(m["num"], m["name"], EN[m["num"]], info["minutes"], date):
            if len(ti) > 100:                 # YouTube giới hạn 100 ký tự: bỏ vế mô tả nhạc cụ
                head, _, tail = ti.rpartition(" | ")
                ti = head.rsplit(" · ", 1)[0] + " | " + tail
            md += [f"### {lang}", "", "Tiêu đề:", "```", ti, "```", "Mô tả:", "```", de, "```", ""]
        md += ["**Thẻ (tags):**", "```", "sleep music, deep sleep, relaxing music, I Ching, Yi Jing, ancient music, "
               "temple music, zither, bamboo flute, water sounds, meditation, nhạc ngủ, nhạc thư giãn, Kinh Dịch, "
               "助眠音乐, 易经, 睡眠用BGM, 수면음악, musique pour dormir, Schlafmusik, NANVAU", "```", ""]
    open(os.path.join(out, "youtube.md"), "w").write("\n".join(md))


if __name__ == "__main__":
    if "--mo-ta" in sys.argv:
        thumbs_mota(sys.argv[sys.argv.index("--mo-ta") + 1])
        sys.exit()
    no_video = "--khong-video" in sys.argv
    if "--tu" in sys.argv:
        qjson = sys.argv[sys.argv.index("--tu") + 1]
        out = os.path.dirname(os.path.abspath(qjson))
        rec = json.load(open(qjson))
    else:
        args = [a for a in sys.argv[1:] if not a.startswith("--")]
        now = datetime.datetime.now()
        out = args[0] if args else f"ngu_{now:%Y-%m-%d_%H%M}"
        os.makedirs(out, exist_ok=True)
        from ten_que_en import TIEN_THIEN
        lines, _ = cast()
        main, _, _ = read_cast(lines)
        count = max(1, TIEN_THIEN[main["upper"]] // 3)   # nhạc ngủ dài: số bài = số Tiên Thiên chia 3
        rec = {"time": now.isoformat(timespec="minutes"), "count_lines": lines, "style": "ngu", "songs": []}
        for s in range(count):
            ln, _ = cast()
            mm, _, _ = read_cast(ln)
            rec["songs"].append({"lines": ln, "seed": secrets.randbits(32),
                                 "file": f"{s + 1:02d}_ngu_que_{mm['num']:02d}_{slug(mm['name'])}.mp3"})
        qjson = os.path.join(out, "que.json")
    rec["style"] = "ngu"
    json.dump(rec, open(qjson, "w"), ensure_ascii=False, indent=1)
    log = [f"# Nhạc ngủ NANVAU · {rec['time']}", ""]
    for s, song in enumerate(rec["songs"], 1):
        f = song["file"] if "ngu" in song["file"] else song["file"].replace("que_", "ngu_que_", 1)
        song["file"] = f
        info = make(song["lines"], song["seed"], os.path.join(out, f))
        log += song_log(s, song["lines"], info, f)
        print("Nhạc:", f, flush=True)
    json.dump(rec, open(qjson, "w"), ensure_ascii=False, indent=1)
    open(os.path.join(out, "que_ngu.md"), "w").write("\n".join(log))
    if not no_video:
        import lam_video as V
        for i in range(len(rec["songs"])):
            V.S.clear()
            print("Video:", V.make_video_ngu(qjson, i), flush=True)

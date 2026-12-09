#!/usr/bin/env python3
"""Gieo quẻ Kinh Dịch rồi làm nhạc thuận theo quẻ.

- Gieo 3 đồng xu cho mỗi hào (6 hào, từ dưới lên). Ngửa = 3, sấp = 2.
  6 = lão âm (động), 7 = thiếu dương, 8 = thiếu âm, 9 = lão dương (động).
- Quẻ đầu tiên định SỐ BÀI: số bài = số hào động (không hào nào động thì 1 bài).
- Mỗi bài gieo một quẻ riêng:
    hạ quái  -> điệu ngũ cung và gốc âm (chỗ thấp, nền đất)
    thượng quái -> âm sắc đi kèm (trời, gió, sấm, núi...)
    hào dương -> một nốt dài, hào âm -> hai nốt ngắn
    hào động -> nốt có luyến láy, và nửa sau bài chuyển sang quẻ biến
- Mỗi câu nhạc đi xuống ở cuối như lúa chín cúi đầu.
  Cả bài đi lên rồi lắng xuống dần, nước làm nền suốt bài.

Chạy: python3 gieo_que_lam_nhac.py [thư_mục_ra]
Dựng lại từ quẻ cũ: python3 gieo_que_lam_nhac.py --tu <thư_mục>/que.json
"""
import datetime
import os
import secrets
import subprocess
import sys

import numpy as np

SR = 44100

# Bát quái: hào từ dưới lên, 1 = dương
TRIGRAMS = {
    (1, 1, 1): "Càn", (1, 1, 0): "Đoài", (1, 0, 1): "Ly", (1, 0, 0): "Chấn",
    (0, 1, 1): "Tốn", (0, 1, 0): "Khảm", (0, 0, 1): "Cấn", (0, 0, 0): "Khôn",
}
TRI_IMAGE = {"Càn": "Trời", "Đoài": "Đầm", "Ly": "Lửa", "Chấn": "Sấm",
             "Tốn": "Gió", "Khảm": "Nước", "Cấn": "Núi", "Khôn": "Đất"}
ORDER = ["Càn", "Chấn", "Khảm", "Cấn", "Khôn", "Tốn", "Ly", "Đoài"]
KING_WEN = [  # hàng = thượng quái, cột = hạ quái, theo ORDER
    [1, 25, 6, 33, 12, 44, 13, 10],
    [34, 51, 40, 62, 16, 32, 55, 54],
    [5, 3, 29, 39, 8, 48, 63, 60],
    [26, 27, 4, 52, 23, 18, 22, 41],
    [11, 24, 7, 15, 2, 46, 36, 19],
    [9, 42, 59, 53, 20, 57, 37, 61],
    [14, 21, 64, 56, 35, 50, 30, 38],
    [43, 17, 47, 31, 45, 28, 49, 58],
]
NAMES = [None,
    "Thuần Càn", "Thuần Khôn", "Thủy Lôi Truân", "Sơn Thủy Mông", "Thủy Thiên Nhu",
    "Thiên Thủy Tụng", "Địa Thủy Sư", "Thủy Địa Tỷ", "Phong Thiên Tiểu Súc", "Thiên Trạch Lý",
    "Địa Thiên Thái", "Thiên Địa Bĩ", "Thiên Hỏa Đồng Nhân", "Hỏa Thiên Đại Hữu", "Địa Sơn Khiêm",
    "Lôi Địa Dự", "Trạch Lôi Tùy", "Sơn Phong Cổ", "Địa Trạch Lâm", "Phong Địa Quan",
    "Hỏa Lôi Phệ Hạp", "Sơn Hỏa Bí", "Sơn Địa Bác", "Địa Lôi Phục", "Thiên Lôi Vô Vọng",
    "Sơn Thiên Đại Súc", "Sơn Lôi Di", "Trạch Phong Đại Quá", "Thuần Khảm", "Thuần Ly",
    "Trạch Sơn Hàm", "Lôi Phong Hằng", "Thiên Sơn Độn", "Lôi Thiên Đại Tráng", "Hỏa Địa Tấn",
    "Địa Hỏa Minh Di", "Phong Hỏa Gia Nhân", "Hỏa Trạch Khuê", "Thủy Sơn Kiển", "Lôi Thủy Giải",
    "Sơn Trạch Tổn", "Phong Lôi Ích", "Trạch Thiên Quải", "Thiên Phong Cấu", "Trạch Địa Tụy",
    "Địa Phong Thăng", "Trạch Thủy Khốn", "Thủy Phong Tỉnh", "Trạch Hỏa Cách", "Hỏa Phong Đỉnh",
    "Thuần Chấn", "Thuần Cấn", "Phong Sơn Tiệm", "Lôi Trạch Quy Muội", "Lôi Hỏa Phong",
    "Hỏa Sơn Lữ", "Thuần Tốn", "Thuần Đoài", "Phong Thủy Hoán", "Thủy Trạch Tiết",
    "Phong Trạch Trung Phu", "Lôi Sơn Tiểu Quá", "Thủy Hỏa Ký Tế", "Hỏa Thủy Vị Tế"]

# Hạ quái -> (tên điệu, các bậc ngũ cung tính bằng nửa cung, gốc so với A1 = 55 Hz)
MODES = {
    "Càn":  ("Bắc", [0, 2, 5, 7, 9], 5),     # D
    "Đoài": ("Bắc sáng", [0, 2, 4, 7, 9], 7),  # E
    "Ly":   ("Xuân", [0, 2, 5, 7, 10], 3),   # C
    "Chấn": ("Bắc", [0, 2, 5, 7, 9], 3),     # C
    "Tốn":  ("Ai", [0, 3, 5, 7, 10], 8),     # F
    "Khảm": ("Ai", [0, 3, 5, 7, 10], 5),     # D
    "Cấn":  ("Xuân", [0, 2, 5, 7, 10], 2),   # B
    "Khôn": ("Oán", [0, 3, 5, 7, 8], 0),     # A
}
COMPANION = {
    "Càn": "chuông ngân", "Đoài": "sáo trúc", "Ly": "dây sáng",
    "Chấn": "trống trầm", "Tốn": "gió thổi", "Khảm": "giọt nước",
    "Cấn": "nền núi trầm", "Khôn": "đệm đất",
}


# ---------------------------------------------------------------- gieo quẻ
def toss_line():
    coins = [3 if secrets.randbits(1) else 2 for _ in range(3)]
    return sum(coins), coins


def cast():
    lines, coins = [], []
    for _ in range(6):
        v, c = toss_line()
        lines.append(v)
        coins.append(c)
    return lines, coins


def hexagram(bits):
    lower, upper = TRIGRAMS[tuple(bits[:3])], TRIGRAMS[tuple(bits[3:])]
    num = KING_WEN[ORDER.index(upper)][ORDER.index(lower)]
    return {"num": num, "name": NAMES[num], "lower": lower, "upper": upper, "bits": bits}


def read_cast(lines):
    main = [1 if v in (7, 9) else 0 for v in lines]
    changed = [(1 - b) if v in (6, 9) else b for b, v in zip(main, lines)]
    moving = [i for i, v in enumerate(lines) if v in (6, 9)]
    return hexagram(main), hexagram(changed), moving


def draw(lines):
    sym = {6: "━━ ━━  ×", 7: "━━━━━", 8: "━━ ━━", 9: "━━━━━  ○"}
    return "\n".join(f"    {sym[v]}" for v in reversed(lines))


# ---------------------------------------------------------------- âm thanh
def env_ar(n, a, r):
    e = np.ones(n)
    a, r = min(int(a * SR), n), min(int(r * SR), n)
    if a:
        e[:a] = np.linspace(0, 1, a)
    if r:
        e[-r:] *= np.linspace(1, 0, r)
    return e


def pluck(freq, dur, amp, bright=1.0, bend=0.0, vib=0.0):
    """Tiếng dây gảy kiểu đàn tranh: nhấn (bend) đầu nốt, rung (vib) cuối nốt."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    semis = bend * np.exp(-t / 0.14)
    f = freq * 2 ** (semis / 12)
    f = f * (1 + vib * 0.007 * np.sin(2 * np.pi * 5.0 * t) * np.clip((t - 0.3) / 0.4, 0, 1))
    ph = 2 * np.pi * np.cumsum(f) / SR
    out = np.zeros(n)
    for h in range(1, 9):
        out += np.sin(h * ph) * np.exp(-t * (1.2 + h * 1.3 / bright)) / h ** 1.25
    return amp * out * env_ar(n, 0.004, 0.08)


def flute(freq, dur, amp, rng):
    n = int(dur * SR)
    t = np.arange(n) / SR
    ph = 2 * np.pi * freq * t + 0.03 * np.sin(2 * np.pi * 4.6 * t)
    breath = lowpass(rng.standard_normal(n), 1800) * 0.08
    out = np.sin(ph) + 0.18 * np.sin(2 * ph) + breath
    return amp * out * env_ar(n, min(0.4, dur / 3), min(0.6, dur / 2))


def bell(freq, dur, amp):
    n = int(dur * SR)
    t = np.arange(n) / SR
    out = sum(w * np.sin(2 * np.pi * freq * r * t) * np.exp(-t * d)
              for r, w, d in [(1, 1, 0.9), (2.76, 0.5, 1.6), (5.4, 0.25, 2.8), (8.9, 0.1, 4)])
    return amp * out * env_ar(n, 0.002, 0.2)


def drum(dur, amp):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = 48 + 30 * np.exp(-t / 0.05)
    return amp * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 4.5) * env_ar(n, 0.003, 0.1)


def spectral(x, shape):
    X = np.fft.rfft(x)
    fr = np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(X * shape(fr), len(x))


def lowpass(x, fc):
    return spectral(x, lambda f: 1 / np.sqrt(1 + (f / fc) ** 4))


def water(n, rng, strength):
    """Sóng: nhiễu hồng lọc, phồng xẹp theo nhịp sóng 7–13 giây."""
    noise = spectral(rng.standard_normal(n),
                     lambda f: np.where(f > 40, (np.maximum(f, 1) / 300) ** -0.5, 0) / np.sqrt(1 + (120 / np.maximum(f, 1)) ** 2)
                     / np.sqrt(1 + (f / 2500) ** 4))
    noise /= np.max(np.abs(noise)) + 1e-9
    t = np.arange(n) / SR
    swell = np.zeros(n)
    for _ in range(4):
        p = rng.uniform(7, 13)
        swell += np.maximum(0, np.sin(2 * np.pi * t / p + rng.uniform(0, 6.28))) ** 2
    swell = 0.35 + swell / 4
    return strength * 0.5 * noise * swell


def wind(n, rng):
    noise = rng.standard_normal(n)
    t = np.arange(n) / SR
    out = spectral(noise, lambda f: np.exp(-((np.log(np.maximum(f, 1)) - np.log(700)) ** 2) / 0.6))
    out /= np.max(np.abs(out)) + 1e-9
    return 0.12 * out * (0.5 + 0.5 * np.sin(2 * np.pi * t / 17 + 1.3)) ** 2


def drops(n, rng, count):
    out = np.zeros(n)
    for _ in range(count):
        s = rng.integers(0, max(1, n - SR))
        d = int(0.12 * SR)
        t = np.arange(d) / SR
        f0 = rng.uniform(900, 1800)
        f = f0 * (1 + 1.2 * t / 0.12)
        out[s:s + d] += 0.06 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 40)
    return out


def drone(freq, n, amp, deep=False):
    t = np.arange(n) / SR
    sw = 0.7 + 0.3 * np.sin(2 * np.pi * t / 23)
    out = np.sin(2 * np.pi * freq * t) + 0.5 * np.sin(2 * np.pi * freq * 1.5 * t + 1)
    out += 0.25 * np.sin(2 * np.pi * freq * 2.003 * t)
    if deep:
        out += 0.6 * np.sin(2 * np.pi * freq / 2 * t)
    return amp * out * sw * env_ar(n, 8, 10)


def reverb(x, rng, seconds=3.2, wet=0.32):
    n = int(seconds * SR)
    t = np.arange(n) / SR
    ir = lowpass(rng.standard_normal(n), 3500) * np.exp(-t * 6.9 / seconds)
    ir /= np.sqrt(np.sum(ir ** 2))
    m = len(x) + n
    y = np.fft.irfft(np.fft.rfft(x, m) * np.fft.rfft(ir, m), m)[:len(x)]
    return (1 - wet) * x + wet * y


def place(buf, sig, start):
    s = int(start * SR)
    e = min(len(buf), s + len(sig))
    if e > s:
        buf[s:e] += sig[:e - s]


# ---------------------------------------------------------------- sáng tác
def compose(lines, seed):
    rng = np.random.default_rng(seed)
    main, changed, moving = read_cast(lines)
    yang = sum(main["bits"])
    bpm = 46 + 3 * yang
    beat = 60 / bpm
    n_phr = 6 + (6 - yang)
    mode_name, scale, root_off = MODES[main["lower"]]
    root = 55 * 2 ** (root_off / 12)
    bright = 1.6 if main["upper"] == "Ly" else 1.0
    ai = mode_name in ("Ai", "Oán")

    def ladder(sc):
        return [root * 2 * 2 ** ((o * 12 + s) / 12) for o in range(3) for s in sc]

    notes = ladder(scale)
    intro, outro = 10.0, 14.0
    phr_len = (12 + 3) * beat
    total = intro + n_phr * phr_len + outro
    n = int(total * SR)
    L, R = np.zeros(n), np.zeros(n)

    def put(sig, start, pan=0.0):
        place(L, sig * np.sqrt(0.5 * (1 - pan)), start)
        place(R, sig * np.sqrt(0.5 * (1 + pan)), start)

    up = main["upper"]
    wstr = 1.4 if "Khảm" in (up, main["lower"]) else 1.0
    wa, wb = water(n, rng, wstr), water(n, rng, wstr)
    L += (wa * 0.9 + wb * 0.3) * 0.6
    R += (wb * 0.9 + wa * 0.3) * 0.6
    dr = drone(root, n, 0.045, deep=(up == "Cấn"))
    L += dr
    R += dr
    if up == "Tốn":
        w = wind(n, rng)
        L += w
        R += np.roll(w, SR // 3)
    if up == "Khảm":
        put(drops(n, rng, int(total / 4)), 0, -0.3)
        put(drops(n, rng, int(total / 4)), 0, 0.3)

    half = n_phr // 2 if moving else n_phr
    t = intro
    for k in range(n_phr):
        cur_bits = main["bits"] if k < half else changed["bits"]
        if k == half and moving:
            notes = ladder(MODES[changed["lower"]][1])
        # đường cong: dâng lên tới giữa bài rồi cúi dần xuống
        arc = np.sin(np.pi * (k + 0.5) / n_phr)
        start_idx = int(4 + 5 * arc + rng.integers(0, 2))
        idx = start_idx
        tt = t
        events = []
        for li, b in enumerate(cur_bits):
            mov = li in moving and k < half
            durs = [2] if b else [1, 1]
            for d in durs:
                events.append((idx, d, mov))
                step = rng.choice([-2, -1, -1, 0, 1], p=[0.2, 0.35, 0.2, 0.1, 0.15])
                idx = int(np.clip(idx + step, 1, len(notes) - 1))
        # câu kết ở bậc gốc thấp: lúa chín cúi đầu
        last = events[-1]
        events[-1] = (min(last[0], 5 if arc > 0.6 else 0), last[1] + 1, last[2])
        for j, (i, d, mov) in enumerate(events):
            dur = d * beat
            bend = 0.0
            if mov or (ai and rng.random() < 0.35):
                bend = -rng.choice([1, 2])
            amp = 0.28 * (0.75 + 0.25 * arc) * (0.85 if j % 2 else 1)
            put(pluck(notes[i], dur + 1.8, amp, bright, bend, vib=1.0 if (d >= 2 or mov) else 0.3),
                tt, pan=rng.uniform(-0.25, 0.15))
            tt += dur
        # tiếng đáp lại sau mỗi câu, thấp hơn một quãng tám
        echo_f = notes[events[-1][0]] / 2
        if up == "Đoài" or up == "Khôn":
            put(flute(echo_f * 2, 3 * beat, 0.09, rng), tt - beat * 0.5, 0.35)
        elif up == "Càn":
            put(bell(echo_f * 4, 4.0, 0.07), tt, 0.4)
        elif up == "Chấn":
            put(drum(1.5, 0.35), t, 0.0)
            put(drum(1.5, 0.2), t + 6 * beat, 0.0)
        else:
            put(pluck(echo_f, 4 * beat, 0.12, 0.7), tt, 0.3)
        t += phr_len

    fade = env_ar(n, 4, 9)
    L, R = reverb(L * fade, rng), reverb(R * fade, rng)
    mix = np.stack([L, R], 1)
    mix /= np.max(np.abs(mix)) + 1e-9
    info = dict(main=main, changed=changed, moving=moving, bpm=bpm, phrases=n_phr,
                mode=mode_name, changed_mode=MODES[changed["lower"]][0] if moving else None,
                companion=COMPANION[up], seconds=total)
    return (mix * 0.89 * 32767).astype(np.int16), info


def write_mp3(pcm, path):
    p = subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-f", "s16le", "-ar", str(SR), "-ac", "2", "-i", "-",
         "-af", "loudnorm=I=-16:TP=-1.5", "-ar", str(SR), "-c:a", "libmp3lame", "-b:a", "192k", path],
        input=pcm.tobytes())
    p.check_returncode()


def slug(s):
    import unicodedata
    s = s.replace("Đ", "D").replace("đ", "d")
    s = unicodedata.normalize("NFD", s).encode("ascii", "ignore").decode()
    return s.replace(" ", "_")


def main():
    import json
    if len(sys.argv) > 2 and sys.argv[1] == "--tu":
        # dựng lại từ quẻ đã gieo (que.json), không gieo lại
        d = os.path.dirname(os.path.abspath(sys.argv[2]))
        data = json.load(open(sys.argv[2]))
        for s, song in enumerate(data["songs"], 1):
            pcm, info = compose(song["lines"], song["seed"])
            write_mp3(pcm, os.path.join(d, song["file"]))
            print(f"Dựng lại bài {s}: {song['file']}")
        return
    now = datetime.datetime.now()
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
        os.path.dirname(os.path.abspath(__file__)), now.strftime("%Y-%m-%d_%H%M"))
    os.makedirs(out, exist_ok=True)

    log = [f"# Gieo quẻ làm nhạc · {now:%d/%m/%Y %H:%M}", ""]
    lines, coins = cast()
    m, c, mv = read_cast(lines)
    n_songs = len(mv) if mv else 1
    record = {"time": now.isoformat(timespec="minutes"), "count_lines": lines, "songs": []}
    log += ["## Quẻ định số bài", "",
            f"**{m['name']}** (quẻ số {m['num']}): {TRI_IMAGE[m['upper']]} trên, {TRI_IMAGE[m['lower']]} dưới",
            "", "```", draw(lines), "```", "",
            f"Số hào động: {len(mv)} → **{n_songs} bài**"
            + (" (quẻ tĩnh thì làm một bài)" if not mv else ""), ""]

    for s in range(1, n_songs + 1):
        lines, coins = cast()
        seed = secrets.randbits(64)
        pcm, info = compose(lines, seed)
        m = info["main"]
        fn = f"bai_{s}_{slug(m['name'])}.mp3"
        write_mp3(pcm, os.path.join(out, fn))
        mm, ss = divmod(int(info["seconds"]), 60)
        log += [f"## Bài {s}: {m['name']}", "",
                "```", draw(lines), "```", "",
                f"- Quẻ chủ: **{m['name']}** (số {m['num']}), {TRI_IMAGE[m['upper']]} trên {TRI_IMAGE[m['lower']]} dưới",
                f"- Hào động: {', '.join(str(i + 1) for i in info['moving']) or 'không'}"
                + (f" → quẻ biến **{info['changed']['name']}**, nửa sau chuyển sang điệu {info['changed_mode']}"
                   if info["moving"] else ""),
                f"- Điệu: {info['mode']} · {info['bpm']} nhịp/phút · {info['phrases']} câu"
                f" · đi kèm: {info['companion']} · dài {mm}:{ss:02d}",
                f"- Tệp: `{fn}`", ""]
        record["songs"].append({"lines": lines, "seed": seed, "file": fn})
        print(f"Bài {s}: {m['name']} → {fn}")

    with open(os.path.join(out, "que.json"), "w") as f:
        json.dump(record, f, ensure_ascii=False, indent=1)
    with open(os.path.join(out, "que.md"), "w") as f:
        f.write("\n".join(log))
    print("\n".join(log))


if __name__ == "__main__":
    main()

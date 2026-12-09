#!/usr/bin/env python3
"""Làm video cho bài nhạc gieo quẻ (bản hòa tấu), hình chạy theo đúng từng nốt nhạc.

- Nền nước xanh, ánh sáng gợn đáy nước, tia nắng từ trên rọi xuống.
- Quẻ hiện dần từng hào (từ dưới lên) ở dạo đầu; điệp khúc cuối chuyển sang quẻ biến.
- Mỗi nốt giai điệu: một vòng sóng lan ra. Tiếng lấp lánh: đốm sáng. Chuông xoay: vòng lớn.
- Tiếng trống: cả khung hình sáng nhẹ theo nhịp. Bọt nước nổi lên, dày hơn ở điệp khúc.
- Đầu mỗi đoạn hiện tên nhạc cụ đang hát. Đầu và cuối bài hiện tên quẻ.

Chạy: python3 lam_video.py <thư_mục>/que.json [--doc]   (--doc: khổ dọc 1080x1920 cho TikTok/Reels)
"""
import json
import math
import os
import subprocess
import sys
import tempfile
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from gieo_que_lam_nhac import TRI_IMAGE
import gieo_que_hoa_tau as H
from ten_que_en import EN, TRI_EN
import canh_chua as C

LOGO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "nanvau", "brand", "logo_ngang.png")

FPS = 30
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
FONT_R = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

# bảng màu từng đoạn: (màu trên, màu dưới, màu ánh sáng, độ sáng gợn nước)
PAL = {
    "intro":  ((10, 34, 52), (2, 8, 20), (120, 200, 230), 0.35),
    "verse":  ((8, 70, 92), (3, 20, 40), (140, 230, 240), 0.55),
    "chorus": ((18, 112, 128), (6, 34, 58), (255, 226, 160), 0.85),
    "bridge": ((24, 30, 78), (6, 8, 30), (170, 170, 255), 0.45),
    "outro":  ((30, 44, 60), (6, 10, 22), (255, 210, 170), 0.35),
}
ROLE_OF = {"intro": "color", "verse1": "lead", "verse2": "lead", "chorus1": "hook",
           "chorus2": "hook", "bridge": "color", "chorus3": "hook", "outro": None}

S = {}  # trạng thái dùng chung cho các tiến trình con


def kind(name):
    return name.rstrip("123") if name[-1].isdigit() else name


def hexagram_layer(bits, moving, W, H_, size, cy=None, ink=None):
    """Vẽ quẻ (đủ 6 hào) và trả về danh sách ảnh: k hào đầu tiên, k = 0..6."""
    bw, bh, gap = int(size), int(size * 0.075), int(size * 0.07)
    total = 6 * bh + 5 * gap
    x0, y0 = (W - bw) // 2, (H_ - total) // 2 - int(H_ * 0.04)
    if cy is not None:
        y0 = int(H_ * cy - total / 2)
    out = []
    for k in range(7):
        img = Image.new("RGBA", (W, H_), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        for i in range(k):
            y = y0 + (5 - i) * (bh + gap)
            col = (255, 214, 140, 235) if i in moving else (230, 248, 255, 225)
            if ink:
                col = (150, 60, 40, 235) if i in moving else (62, 44, 34, 225)
            if bits[i]:
                d.rounded_rectangle([x0, y, x0 + bw, y + bh], radius=bh // 2, fill=col)
            else:
                half = int(bw * 0.43)
                d.rounded_rectangle([x0, y, x0 + half, y + bh], radius=bh // 2, fill=col)
                d.rounded_rectangle([x0 + bw - half, y, x0 + bw, y + bh], radius=bh // 2, fill=col)
        glow = img.filter(ImageFilter.GaussianBlur(size * (0.02 if ink else 0.05)))
        both = Image.alpha_composite(glow, img)
        out.append(np.asarray(both).astype(np.float32) / 255)
    return out


def text_layer(W, H_, lines):
    img = Image.new("RGBA", (W, H_), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for txt, font, y, col in lines:
        w = d.textlength(txt, font=font)
        d.text(((W - w) / 2 + 2, y + 2), txt, font=font, fill=(0, 0, 0, 140))
        d.text(((W - w) / 2, y), txt, font=font, fill=col)
    return np.asarray(img).astype(np.float32) / 255


def setup(qjson, idx, W, H_):
    data = json.load(open(qjson))
    s = data["songs"][idx]
    style = data.get("style", "hoa_tau")
    if style == "ngu":
        import nhac_ngu as NG
        song, programs, volumes, info = NG.compose_ngu(s["lines"], s["seed"])
    else:
        song, programs, volumes, info = H.compose(s["lines"], s["seed"], style)
    ev = [(t, m.channel, m.note, m.velocity) for t, _, m in song.ev
          if m.type == "note_on" and m.velocity > 0]
    melody = [(t, p, v) for t, c, p, v in ev if c in (H.VERSE, H.HOOK, H.COLOR)]
    S.update(W=W, H=H_, info=info, dur=info["seconds"],
             melody=np.array(melody) if melody else np.zeros((0, 3)),
             spark=np.array([(t, p) for t, c, p, v in ev if c == H.SPARK]) if ev else np.zeros((0, 2)),
             kicks=np.array([t for t, c, p, v in ev if c == H.DRUM and p in (36, 41, 75)]),
             style=style,
             bowls=np.array([t for t, c, p, v in ev if c == H.BOWL]),
             sections=info["sections"])
    scale = min(W, H_)
    m, c = info["main"], info["changed"]
    co = style in ("co_phong", "ngu")
    hs, hcy = (scale * 0.20, 0.20) if co else (scale * 0.42, None)
    S["hex_main"] = hexagram_layer(m["bits"], info["moving"], W, H_, hs, hcy, co)
    S["hex_changed"] = hexagram_layer(c["bits"], [], W, H_, hs, hcy, co)
    if co:
        S["canh"] = C.build(W, H_)
        rngp = np.random.default_rng(3)
        S["petal"] = np.stack([rngp.uniform(0, 1, 40), rngp.uniform(0, 1, 40), rngp.uniform(0.02, 0.05, 40),
                               rngp.uniform(0, 6.28, 40), rngp.uniform(2, 4.5, 40)], 1)
    fb = ImageFont.truetype(FONT_B, int(scale * 0.085))
    fr = ImageFont.truetype(FONT_R, int(scale * 0.034))
    fs = ImageFont.truetype(FONT_R, int(scale * 0.028))
    yb = int(H_ * 0.70)
    sub = f"{TRI_IMAGE[m['upper']]} trên · {TRI_IMAGE[m['lower']]} dưới"
    if info["moving"]:
        sub += f"  →  quẻ biến {c['name']}"
    en = f"Hexagram {m['num']} · {EN[m['num']]} · {TRI_EN[m['upper']]} over {TRI_EN[m['lower']]}"
    S["title"] = text_layer(W, H_, [(m["name"], fb, yb, (255, 246, 225, 255)),
                                    (en, fr, yb + int(scale * 0.11), (232, 194, 122, 240)),
                                    (sub, fs, yb + int(scale * 0.165), (210, 236, 245, 220))])
    S["end"] = text_layer(W, H_, [(m["name"], fb, yb, (255, 246, 225, 255)),
                                  ("Như nước ở chỗ thấp, mọi dòng tự chảy về", fr,
                                   yb + int(scale * 0.11), (225, 240, 245, 235)),
                                  ("Like water, it finds the low place · NANVAU", fs,
                                   yb + int(scale * 0.165), (232, 194, 122, 230))])
    S["labels"] = {}
    for name, a, b in info["sections"]:
        role = ROLE_OF.get(name)
        if role:
            S["labels"][name] = text_layer(W, H_, [("♪ " + info["inst"][role][0], fs,
                                                    int(H_ * 0.90), (235, 245, 250, 230))])
    # logo NANVAU ở góc dưới phải
    wm = np.zeros((H_, W, 4), np.float32)
    if os.path.exists(LOGO):
        lg = Image.open(LOGO)
        lh = int(scale * 0.042)
        lg = lg.resize((int(lg.width * lh / lg.height), lh), Image.LANCZOS)
        mg = int(scale * 0.035)
        x0, y0 = W - lg.width - mg, H_ - lh - mg
        wm[y0:y0 + lh, x0:x0 + lg.width] = np.asarray(lg).astype(np.float32) / 255
        wm[..., 3] *= 0.6
    S["wm"] = wm
    # các lớp cố định
    yy, xx = np.mgrid[0:H_, 0:W].astype(np.float32)
    S["grad"] = (yy / H_)[..., None]
    r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H_ / 2) / (H_ / 2)) ** 2)
    S["vign"] = np.clip(1.15 - 0.55 * r ** 1.6, 0.25, 1)[..., None]
    rays = np.zeros((H_, W), np.float32)
    for k in range(5):
        cx = W * (0.15 + 0.18 * k)
        rays += np.exp(-((xx - cx - (yy * 0.35)) / (W * 0.035)) ** 2) * (1 - yy / H_) ** 2
    S["rays"] = rays[..., None]
    rng = np.random.default_rng(7)
    S["bub"] = np.stack([rng.uniform(0, 1, 160), rng.uniform(0, 1, 160), rng.uniform(0.02, 0.06, 160),
                         rng.uniform(0, 6.28, 160), rng.uniform(1.5, 4, 160)], 1)
    S["small"] = (W // 8, H_ // 8)
    sy, sx = np.mgrid[0:H_ // 8, 0:W // 8].astype(np.float32)
    S["sxy"] = (sx / (W // 8) * 9, sy / (H_ // 8) * 6)
    return info


def section_at(t):
    secs = S["sections"]
    for i, (name, a, b) in enumerate(secs):
        if t < b:
            return i, name, a, b
    return len(secs) - 1, secs[-1][0], secs[-1][1], secs[-1][2]


def palette(t):
    i, name, a, b = section_at(t)
    cur = PAL[kind(name)]
    prev = PAL[kind(S["sections"][i - 1][0])] if i > 0 else cur
    f = np.clip((t - a) / 2.0, 0, 1)  # chuyển màu trong 2 giây
    mix = [tuple(np.array(p) * (1 - f) + np.array(c) * f) if isinstance(c, tuple) else p * (1 - f) + c * f
           for p, c in zip(prev, cur)]
    return mix, name, a


def env_since(times, t, tau):
    d = t - times[(times <= t) & (times > t - 6 * tau)]
    return float(np.sum(np.exp(-d / tau))) if len(d) else 0.0


def frame(fi):
    if S.get("style") in ("co_phong", "ngu"):
        return frame_co(fi)
    t = fi / FPS
    W, H_ = S["W"], S["H"]
    (top, bot, light, caus), name, a = palette(t)
    top, bot, light = np.array(top, np.float32), np.array(bot, np.float32), np.array(light, np.float32)
    img = top * (1 - S["grad"]) + bot * S["grad"]

    # gợn sáng đáy nước
    sx, sy = S["sxy"]
    c = np.sin(sx * 1.3 + t * 0.9) + np.sin(sy * 1.7 - t * 0.7 + sx * 0.4) + np.sin((sx - sy) * 1.1 + t * 1.3)
    c2 = np.sin(sx * 2.1 - t * 1.1 + 2) + np.sin(sy * 2.3 + t * 0.8 + sx * 0.7)
    cm = np.exp(-np.abs(c) * 2.5) * 0.7 + np.exp(-np.abs(c2) * 3.0) * 0.5
    small = Image.fromarray((np.clip(cm, 0, 1) * 255).astype(np.uint8))
    cm_big = np.asarray(small.resize((W, H_), Image.BILINEAR)).astype(np.float32)[..., None] / 255
    kick = min(1.0, env_since(S["kicks"], t, 0.18))
    img += light * cm_big * (0.22 * caus) * (1 - 0.6 * S["grad"])
    img += light * S["rays"] * (0.10 + 0.05 * np.sin(t * 0.4)) * caus
    img *= 1 + 0.07 * kick

    # quẻ
    fx = np.zeros((H_, W, 4), np.float32)
    k_secs = S["sections"]
    intro_a, intro_b = k_secs[0][1], k_secs[0][2]
    n_lines = int(np.clip((t - intro_a) / ((intro_b - intro_a) / 6.5), 0, 6))
    i_sec = section_at(t)[0]
    hexes = S["hex_main"]
    alpha = 0.95 if t < intro_b else (0.42 + (0.18 if kind(name) == "chorus" else 0) + 0.12 * kick)
    if name in ("chorus3", "outro") and S["info"]["moving"]:
        f = np.clip((t - a) / 3.0, 0, 1) if name == "chorus3" else 1
        layer = hexes[6] * (1 - f) + S["hex_changed"][6] * f
    else:
        layer = hexes[n_lines] if t < intro_b else hexes[6]
    if t < intro_b and n_lines < 6:  # hào đang hiện
        frac = ((t - intro_a) / ((intro_b - intro_a) / 6.5)) % 1
        layer = layer * 1 + (hexes[n_lines + 1] - layer) * frac
    over = [(layer, alpha)]

    # chữ
    if t < intro_b + 2:
        f = np.clip((t - 1.5) / 2, 0, 1) * np.clip((intro_b + 2 - t) / 2, 0, 1)
        over.append((S["title"], f))
    if name in S["labels"] and t - a < 5:
        f = np.clip((t - a) / 0.8, 0, 1) * np.clip((a + 5 - t) / 1.2, 0, 1)
        over.append((S["labels"][name], f))
    if name == "outro":
        f = np.clip((t - a - 1) / 2.5, 0, 1)
        over.append((S["end"], f))
    for lay, al in over:
        if al <= 0:
            continue
        aa = lay[..., 3:4] * al
        img = img * (1 - aa) + lay[..., :3] * 255 * aa

    # sóng, đốm sáng, bọt nước
    fxi = Image.new("RGBA", (W, H_), (0, 0, 0, 0))
    d = ImageDraw.Draw(fxi)
    sc = min(W, H_)
    mel = S["melody"]
    if len(mel):
        rec = mel[(mel[:, 0] <= t) & (mel[:, 0] > t - 3.0)]
        for nt, p, v in rec:
            age = t - nt
            x = W * (0.12 + 0.76 * ((p * 0.618) % 1))
            y = H_ * (0.50 + 0.38 * ((p * 0.377 + nt * 0.13) % 1))
            r = sc * (0.01 + 0.17 * (age / 3.0) ** 0.6)
            al = int(200 * (v / 127) * (1 - age / 3.0) ** 1.5)
            d.ellipse([x - r, y - r * 0.42, x + r, y + r * 0.42], outline=(225, 250, 255, al), width=2)
            if r > sc * 0.04:
                r2 = r * 0.62
                d.ellipse([x - r2, y - r2 * 0.42, x + r2, y + r2 * 0.42], outline=(225, 250, 255, al // 2), width=1)
    sp = S["spark"]
    if len(sp):
        for nt, p in sp[(sp[:, 0] <= t) & (sp[:, 0] > t - 1.2)]:
            age = t - nt
            x = W * ((p * 0.731 + nt * 0.37) % 1)
            y = H_ * (0.06 + 0.4 * ((p * 0.291 + nt * 0.71) % 1))
            al = int(255 * (1 - age / 1.2) ** 2)
            s = sc * 0.012 * (1 - age / 1.2) + 2
            d.ellipse([x - s, y - s, x + s, y + s], fill=(255, 245, 210, al))
            d.line([x - s * 3, y, x + s * 3, y], fill=(255, 245, 210, al // 2), width=1)
            d.line([x, y - s * 3, x, y + s * 3], fill=(255, 245, 210, al // 2), width=1)
    for bt in S["bowls"]:
        age = t - bt
        if 0 <= age < 7:
            r = sc * (0.05 + 0.6 * age / 7)
            al = int(110 * (1 - age / 7) ** 1.2)
            d.ellipse([W / 2 - r, H_ / 2 - r, W / 2 + r, H_ / 2 + r], outline=(255, 232, 190, al), width=3)
    dens = {"intro": 0.25, "verse": 0.45, "chorus": 1.0, "bridge": 0.3, "outro": 0.25}[kind(name)]
    for i, (bx, by, spd, ph, rr) in enumerate(S["bub"]):
        if i > len(S["bub"]) * dens:
            break
        y = (by - t * spd) % 1.0
        x = bx + 0.01 * np.sin(t * 1.3 + ph)
        al = int(120 * min(1, y * 3) * min(1, (1 - y) * 4))
        r = rr * sc / 720
        d.ellipse([x * W - r, y * H_ - r, x * W + r, y * H_ + r], outline=(220, 245, 255, al), width=1)
    blur = fxi.filter(ImageFilter.GaussianBlur(2))
    fa = np.asarray(Image.alpha_composite(blur, fxi)).astype(np.float32) / 255
    img = img * (1 - fa[..., 3:4]) + fa[..., :3] * 255 * fa[..., 3:4]

    img *= S["vign"]
    wa = S["wm"][..., 3:4]
    img = img * (1 - wa) + S["wm"][..., :3] * 255 * wa
    fade = min(1.0, t / 1.5, max(0.0, (S["dur"] - t) / 3.0))
    img *= fade
    return np.clip(img, 0, 255).astype(np.uint8).tobytes()


def frame_co(fi):
    """Khung hình cảnh đền chùa cổ, màu phim vintage."""
    t = fi / FPS
    W, H_ = S["W"], S["H"]
    L = S["canh"]
    hz = L["horizon"]
    rng = np.random.default_rng(fi * 7 + 1)
    img = L["scene"].copy()
    img[hz:] = C.reflect(L["scene"], hz, t, H_, W)
    i_sec, name, a, b = section_at(t)
    kick = min(1.0, env_since(S["kicks"], t, 0.2))
    off = int(t * 14) % W
    mist = L["mist"][:, off:off + W][..., None]
    img = img * (1 - 0.45 * mist) + np.array([238, 218, 192], np.float32) * 0.45 * mist

    fxi = Image.new("RGBA", (W, H_), (0, 0, 0, 0))
    d = ImageDraw.Draw(fxi)
    sc = min(W, H_)
    sx, sy = L["sun"]
    for _ in range(26):                      # lấp lánh nắng trên mặt hồ
        y = hz + 4 + rng.uniform(0, 1) ** 1.6 * (H_ - hz) * 0.8
        x = sx + rng.normal(0, 12 + (y - hz) * 0.25)
        ln = rng.uniform(4, 14)
        d.line([(x - ln, y), (x + ln, y)], fill=(255, 232, 190, int(rng.uniform(60, 150))), width=1)
    mel = S["melody"]
    if len(mel):
        for nt, p, v in mel[(mel[:, 0] <= t) & (mel[:, 0] > t - 3.5)]:
            age = t - nt
            x = W * (0.18 + 0.66 * ((p * 0.618) % 1))
            y = hz + (H_ - hz) * (0.15 + 0.6 * ((p * 0.377 + nt * 0.13) % 1))
            r = sc * (0.01 + 0.16 * (age / 3.5) ** 0.6)
            al = int(170 * (v / 127) * (1 - age / 3.5) ** 1.5)
            d.ellipse([x - r, y - r * 0.2, x + r, y + r * 0.2], outline=(250, 236, 205, al), width=2)
            if r > sc * 0.04:
                d.ellipse([x - r * 0.6, y - r * 0.12, x + r * 0.6, y + r * 0.12], outline=(250, 236, 205, al // 2), width=1)
    sp = S["spark"]
    if len(sp):
        for nt, p in sp[(sp[:, 0] <= t) & (sp[:, 0] > t - 1.2)]:
            age = t - nt
            x = W * ((p * 0.731 + nt * 0.37) % 1)
            y = H_ * (0.08 + 0.4 * ((p * 0.291 + nt * 0.71) % 1))
            al = int(220 * (1 - age / 1.2) ** 2)
            s_ = sc * 0.008 * (1 - age / 1.2) + 1.5
            d.ellipse([x - s_, y - s_, x + s_, y + s_], fill=(255, 236, 190, al))
    for bt in S["bowls"]:                   # chuông chùa: quầng sáng quanh mặt trời
        age = t - bt
        if 0 <= age < 7:
            r = sc * (0.07 + 0.35 * age / 7)
            d.ellipse([sx - r, sy - r, sx + r, sy + r], outline=(255, 226, 170, int(110 * (1 - age / 7))), width=3)
    period = 26.0                            # đàn chim bay ngang
    ph = (t % period) / period
    if ph < 0.55:
        fx0 = W * (1.05 - ph / 0.55 * 1.2)
        for k in range(5):
            bx = fx0 + k * 22 + (k % 2) * 8
            by = H_ * 0.22 + k * 9 + 3 * math.sin(t * 6 + k)
            wing = 5 * math.sin(t * 9 + k)
            d.line([(bx - 7, by - wing), (bx, by), (bx + 7, by - wing)], fill=(70, 56, 46, 200), width=2)
    for bx_, by_, spd, ph0, rr in S["petal"]:   # cánh hoa rơi
        y = (by_ + t * spd) % 1.0
        x = (bx_ + 0.04 * math.sin(t * 0.8 + ph0) - t * spd * 0.4) % 1.0
        al = int(170 * min(1, y * 4) * min(1, (1 - y) * 4))
        r = rr * sc / 720
        d.ellipse([x * W - r * 1.4, y * H_ - r * 0.7, x * W + r * 1.4, y * H_ + r * 0.7], fill=(228, 168, 156, al))
    fa = np.asarray(Image.alpha_composite(fxi.filter(ImageFilter.GaussianBlur(1.2)), fxi)).astype(np.float32) / 255
    img = img * (1 - fa[..., 3:4]) + fa[..., :3] * 255 * fa[..., 3:4]

    # quẻ trên trời, chữ
    intro_a, intro_b = S["sections"][0][1], S["sections"][0][2]
    hexes = S["hex_main"]
    step = (intro_b - intro_a) / 6.5
    n_lines = int(np.clip((t - intro_a) / step, 0, 6))
    if name in ("chorus3", "outro") and S["info"]["moving"]:
        f = np.clip((t - a) / 3.0, 0, 1) if name == "chorus3" else 1
        layer = hexes[6] * (1 - f) + S["hex_changed"][6] * f
    elif t < intro_b and n_lines < 6:
        frac = ((t - intro_a) / step) % 1
        layer = hexes[n_lines] + (hexes[n_lines + 1] - hexes[n_lines]) * frac
    else:
        layer = hexes[6]
    alpha = 0.85 if t < intro_b else 0.45 + 0.1 * kick
    over = [(layer, alpha)]
    if t < intro_b + 2:
        over.append((S["title"], np.clip((t - 1.5) / 2, 0, 1) * np.clip((intro_b + 2 - t) / 2, 0, 1)))
    if name in S["labels"] and t - a < 5:
        over.append((S["labels"][name], np.clip((t - a) / 0.8, 0, 1) * np.clip((a + 5 - t) / 1.2, 0, 1)))
    if name == "outro":
        over.append((S["end"], np.clip((t - a - 1) / 2.5, 0, 1)))
    fr = L["front"]
    img = img * (1 - fr[..., 3:4]) + fr[..., :3] * 255 * fr[..., 3:4]
    for lay, al in over:
        if al > 0:
            aa = lay[..., 3:4] * al
            img = img * (1 - aa) + lay[..., :3] * 255 * aa
    img *= 1 + 0.05 * kick
    img = C.grade(img, t, rng, W, H_, S["vign"])
    wa = S["wm"][..., 3:4]
    img = img * (1 - wa) + S["wm"][..., :3] * 255 * wa
    img *= min(1.0, t / 2.0, max(0.0, (S["dur"] - t) / 3.0))
    return np.clip(img, 0, 255).astype(np.uint8).tobytes()


def worker(args):
    qjson, idx, W, H_, f0, f1, out, adur = args
    if not S:
        setup(qjson, idx, W, H_)
    S["dur"] = adur
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                          "-s", f"{W}x{H_}", "-r", str(FPS), "-i", "-", "-c:v", "libx264",
                          "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", out],
                         stdin=subprocess.PIPE)
    for fi in range(f0, f1):
        p.stdin.write(frame(fi))
    p.stdin.close()
    p.wait()
    return out


def make_video(qjson, idx, vertical=False):
    d = os.path.dirname(os.path.abspath(qjson))
    data = json.load(open(qjson))
    s = data["songs"][idx]
    W, H_ = (1080, 1920) if vertical else (1280, 720)
    info = setup(qjson, idx, W, H_)
    audio = os.path.join(d, s["file"])
    adur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                 "-of", "csv=p=0", audio], capture_output=True, text=True).stdout)
    S["dur"] = adur
    nf = int(adur * FPS)
    nproc = max(1, (os.cpu_count() or 2))
    with tempfile.TemporaryDirectory() as tmp:
        cuts = np.linspace(0, nf, nproc + 1).astype(int)
        jobs = [(qjson, idx, W, H_, int(cuts[k]), int(cuts[k + 1]), os.path.join(tmp, f"p{k:02d}.mp4"), adur)
                for k in range(nproc)]
        S.clear()
        with Pool(nproc) as pool:
            parts = pool.map(worker, jobs)
        lst = os.path.join(tmp, "list.txt")
        open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
        out = os.path.join(d, os.path.splitext(s["file"])[0] + ("_doc" if vertical else "") + ".mp4")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-i", audio,
                        "-c:v", "copy", "-c:a", "aac", "-b:a", "224k", "-shortest",
                        "-movflags", "+faststart", out], check=True)
    return out


def worker_ngu(args):
    """Vẽ một dãy khung, mỗi khung = trộn hai thời điểm (để nối vòng lặp êm), nhân độ sáng g."""
    qjson, idx, W, H_, specs, out, adur = args
    if not S:
        setup(qjson, idx, W, H_)
    S["dur"] = adur
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                          "-s", f"{W}x{H_}", "-r", str(FPS), "-i", "-", "-vf", "hqdn3d=5:4:8:6", "-c:v", "libx264",
                          "-preset", "medium", "-crf", "28", "-pix_fmt", "yuv420p", "-g", str(FPS * 4), out],
                         stdin=subprocess.PIPE)
    for fa, fb, w, g in specs:
        img = np.frombuffer(frame(fa), np.uint8).astype(np.float32)
        if fb is not None and w < 1:
            img = img * w + np.frombuffer(frame(fb), np.uint8).astype(np.float32) * (1 - w)
        p.stdin.write(np.clip(img * g, 0, 255).astype(np.uint8).tobytes())
    p.stdin.close()
    p.wait()
    return out


def make_video_ngu(qjson, idx, T0=80, L=120, F=4):
    """Video nhạc ngủ dài: dựng phần mở đầu (quẻ hiện dần, tên bài), rồi một đoạn cảnh L giây
    nối vòng êm (khung cuối liền khung đầu), lặp cho đủ bài, đoạn cuối tối dần."""
    d = os.path.dirname(os.path.abspath(qjson))
    s = json.load(open(qjson))["songs"][idx]
    W, H_ = 1280, 720
    audio = os.path.join(d, s["file"])
    adur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                 "-of", "csv=p=0", audio], capture_output=True, text=True).stdout)
    f0, fl, ff = T0 * FPS, L * FPS, F * FPS
    intro = []
    for fi in range(f0):
        w = 1.0 if fi < f0 - ff else 1 - (fi - (f0 - ff)) / ff
        intro.append((fi, fi + fl, w, 1.0))
    loop = []
    for k in range(fl):
        loop.append((f0 + k, f0 + fl + k, k / ff, 1.0) if k < ff else (f0 + k, None, 1.0, 1.0))
    rest = int(adur * FPS) - f0
    n_full, rem = divmod(rest, fl)
    if rem < 15 * FPS and n_full:
        n_full -= 1
        rem += fl
    tail = []
    for k in range(rem):
        fa, fb, w, _ = loop[k % fl]
        tail.append((fa, fb, w, float(np.clip((rem - k) / (10 * FPS), 0, 1))))
    nproc = os.cpu_count() or 2
    with tempfile.TemporaryDirectory() as tmp:
        jobs, names = [], {}
        for nm, specs in (("intro", intro), ("loop", loop), ("tail", tail)):
            cuts = np.linspace(0, len(specs), nproc + 1).astype(int)
            names[nm] = []
            for k in range(nproc):
                if cuts[k + 1] > cuts[k]:
                    out = os.path.join(tmp, f"{nm}{k:02d}.mp4")
                    names[nm].append(out)
                    jobs.append((qjson, idx, W, H_, specs[cuts[k]:cuts[k + 1]], out, adur))
        S.clear()
        with Pool(nproc) as pool:
            pool.map(worker_ngu, jobs, chunksize=1)
        order = names["intro"] + names["loop"] * n_full + names["tail"]
        lst = os.path.join(tmp, "list.txt")
        open(lst, "w").write("".join(f"file '{p}'\n" for p in order))
        out = os.path.join(d, os.path.splitext(s["file"])[0] + ".mp4")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-i", audio,
                        "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest",
                        "-movflags", "+faststart", out], check=True)
    return out


if __name__ == "__main__":
    q = sys.argv[1]
    vert = "--doc" in sys.argv
    n = len(json.load(open(q))["songs"])
    for i in range(n):
        print(make_video(q, i, vert))

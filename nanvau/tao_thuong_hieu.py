#!/usr/bin/env python3
"""Bộ nhận diện thương hiệu NANVAU · I Ching Music.

Tạo ra (trong thư mục brand/):
  logo_mark.png           biểu tượng: vòng vàng + quẻ Địa Sơn Khiêm + làn nước (nền trong suốt)
  logo_ngang.png          biểu tượng + chữ NANVAU · I CHING MUSIC (nền trong suốt)
  logo_chan_dung.png      logo tròn có chân dung anh Nam (màu tự nhiên, nền núi và nước)
  logo_chan_dung_tong_xanh.png  bản tông xanh–kem
  avatar_youtube.png      800x800, ảnh đại diện kênh
  banner_youtube.png      2560x1440, ảnh bìa kênh (chữ nằm trong vùng an toàn 1546x423)
  watermark_youtube.png   150x150, hình mờ thương hiệu cho YouTube Studio
  bang_nhan_dien.png      bảng tổng hợp: logo, màu, font

Quẻ biểu tượng: Địa Sơn Khiêm (số 15) - núi nằm dưới đất, cao mà ở chỗ thấp.
"""
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "brand")
CUTOUT = os.path.join(HERE, "src", "cutout_2.png")   # ảnh thái cực quyền bên hồ

INK = (11, 30, 45)
DEEP = (8, 52, 66)
TEAL = (31, 122, 133)
GOLD = (232, 194, 122)
CREAM = (245, 238, 220)
COLORS = [("Mực đêm", INK), ("Nước sâu", DEEP), ("Ngọc nước", TEAL), ("Vàng nắng", GOLD), ("Kem giấy", CREAM)]

F_SANS = "/usr/share/fonts/truetype/montserrat/Montserrat-SemiBold.ttf"
F_SANS_L = "/usr/share/fonts/truetype/montserrat/Montserrat-Light.ttf"
F_SANS_M = "/usr/share/fonts/truetype/montserrat/Montserrat-Medium.ttf"
F_SERIF = "/usr/share/fonts/opentype/ebgaramond/EBGaramond12-Regular.otf"
F_SERIF_I = "/usr/share/fonts/opentype/ebgaramond/EBGaramond12-Italic.otf"

KHIEM = [0, 0, 1, 0, 0, 0]  # hào từ dưới lên


def font(path, size):
    return ImageFont.truetype(path, int(size))


def spaced(draw, xy, text, fnt, fill, spacing, anchor_center=True):
    """Vẽ chữ giãn cách; trả về chiều rộng."""
    widths = [draw.textlength(ch, font=fnt) for ch in text]
    total = sum(widths) + spacing * (len(text) - 1)
    x, y = xy
    if anchor_center:
        x -= total / 2
    for ch, w in zip(text, widths):
        draw.text((x, y), ch, font=fnt, fill=fill)
        x += w + spacing
    return total


def hexagram(draw, cx, cy, w, bits, color, gold_line=None):
    bh = w * 0.085
    gap = w * 0.075
    total = 6 * bh + 5 * gap
    y0 = cy - total / 2
    for i, b in enumerate(bits):
        y = y0 + (5 - i) * (bh + gap)
        col = GOLD if (gold_line is not None and i == gold_line) else color
        if b:
            draw.rounded_rectangle([cx - w / 2, y, cx + w / 2, y + bh], radius=bh / 2, fill=col)
        else:
            h = w * 0.42
            draw.rounded_rectangle([cx - w / 2, y, cx - w / 2 + h, y + bh], radius=bh / 2, fill=col)
            draw.rounded_rectangle([cx + w / 2 - h, y, cx + w / 2, y + bh], radius=bh / 2, fill=col)
    return y0, y0 + total


def wave(draw, cx, y, w, amp, color, width, phase=0.0, cycles=2.0):
    pts = []
    for k in range(121):
        x = cx - w / 2 + w * k / 120
        env = math.sin(math.pi * k / 120)
        pts.append((x, y + amp * env * math.sin(2 * math.pi * cycles * k / 120 + phase)))
    draw.line(pts, fill=color, width=int(width), joint="curve")


def mark(size, color=CREAM, ring=GOLD, bg=None):
    """Biểu tượng: vòng tròn, quẻ Khiêm (hào dương vàng), làn nước dưới."""
    S = size * 4
    img = Image.new("RGBA", (S, S), bg + (255,) if bg else (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    c = S / 2
    r = S * 0.46
    d.ellipse([c - r, c - r, c + r, c + r], outline=ring, width=int(S * 0.028))
    top, bot = hexagram(d, c, c - S * 0.06, S * 0.42, KHIEM, color, gold_line=2)
    wave(d, c, bot + S * 0.085, S * 0.46, S * 0.028, ring, S * 0.02, cycles=1.5)
    wave(d, c, bot + S * 0.15, S * 0.30, S * 0.02, ring + (150,), S * 0.014, phase=1.2, cycles=1.5)
    return img.resize((size, size), Image.LANCZOS)


def logo_ngang(h, color=CREAM):
    S = h * 4
    m = mark(S, color)
    fw = font(F_SANS, S * 0.40)
    ft = font(F_SANS_L, S * 0.13)
    tmp = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    w1 = sum(tmp.textlength(ch, font=fw) for ch in "NANVAU") + S * 0.06 * 5
    W = int(S * 1.15 + w1 + S * 0.1)
    img = Image.new("RGBA", (W, S), (0, 0, 0, 0))
    img.alpha_composite(m, (0, 0))
    d = ImageDraw.Draw(img)
    x0 = S * 1.12
    spaced(d, (x0, S * 0.16), "NANVAU", fw, color, S * 0.06, anchor_center=False)
    spaced(d, (x0 + S * 0.01, S * 0.66), "I CHING MUSIC", ft, GOLD, S * 0.055, anchor_center=False)
    return img.resize((W // 4, h), Image.LANCZOS)


def radial(S, inner, outer, cy=0.45):
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
    r = np.sqrt((xx - S / 2) ** 2 + (yy - S * cy) ** 2) / (S * 0.6)
    r = np.clip(r, 0, 1)[..., None]
    arr = np.array(inner, np.float32) * (1 - r) + np.array(outer, np.float32) * r
    return Image.fromarray(arr.astype(np.uint8)).convert("RGBA")


def duotone(cut):
    rgb = np.asarray(cut.convert("RGB")).astype(np.float32) / 255
    a = np.asarray(cut)[..., 3]
    lum = rgb @ np.array([0.3, 0.59, 0.11], np.float32)
    sel = lum[a > 128]
    lo, hi = np.percentile(sel, 3), np.percentile(sel, 99)
    lum = np.clip((lum - lo) / (hi - lo), 0, 1) ** 0.85
    stops = [(0.0, INK), (0.45, TEAL), (0.8, (214, 222, 200)), (1.0, CREAM)]
    out = np.zeros(lum.shape + (3,), np.float32)
    for (p0, c0), (p1, c1) in zip(stops, stops[1:]):
        m = (lum >= p0) & (lum <= p1)
        f = ((lum - p0) / (p1 - p0))[..., None]
        out[m] = (np.array(c0) * (1 - f) + np.array(c1) * f)[m]
    img = Image.fromarray(out.astype(np.uint8)).convert("RGBA")
    img.putalpha(Image.fromarray(a))
    return img


def warm(cut):
    rgb = np.asarray(cut.convert("RGB")).astype(np.float32)
    rgb = rgb * np.array([1.06, 1.0, 0.94]) + 6
    rgb = (rgb - 128) * 1.08 + 128
    img = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)).convert("RGBA")
    img.putalpha(cut.getchannel("A"))
    return img


def arc_text(img, text, fnt, cx, cy, radius, center_deg, color, spacing, bottom=False):
    """Chữ chạy theo vòng tròn, luôn đọc từ trái sang phải."""
    d = ImageDraw.Draw(img)
    widths = [d.textlength(ch, font=fnt) for ch in text]
    total = sum(widths) + spacing * (len(text) - 1)
    half = total / radius / 2
    sign = 1 if bottom else -1           # trên: đi theo chiều kim đồng hồ; dưới: ngược lại
    a = math.radians(center_deg) - sign * half
    asc, desc = fnt.getmetrics()
    for ch, w in zip(text, widths):
        mid = a + sign * (w / 2) / radius
        size = int(max(w, asc + desc) * 2 + 4)
        tile = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        ImageDraw.Draw(tile).text((size / 2 - w / 2, size / 2 - (asc + desc) / 2), ch, font=fnt, fill=color)
        rot = math.degrees(mid) - (270 if bottom else 90)
        tile = tile.rotate(rot, resample=Image.BICUBIC)
        x = cx + radius * math.cos(mid)
        y = cy - radius * math.sin(mid)
        img.alpha_composite(tile, (int(x - size / 2), int(y - size / 2)))
        a += sign * (w + spacing) / radius


def load_cutout():
    import cv2
    cut = Image.open(CUTOUT)
    rgb = np.asarray(cut.convert("RGB"))
    rgb = cv2.bilateralFilter(rgb, 5, 18, 5)
    blur = cv2.GaussianBlur(rgb, (0, 0), 1.5)
    rgb = cv2.addWeighted(rgb, 1.25, blur, -0.25, 0)
    img = Image.fromarray(rgb).convert("RGBA")
    img.putalpha(cut.getchannel("A"))
    return img


def portrait_badge(size, colored=True):
    S = 2048
    img = radial(S, (24, 96, 108), INK)
    d = ImageDraw.Draw(img)
    # dãy núi xa (quẻ Khiêm: núi ở dưới đất) và mặt nước
    lay = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ld = ImageDraw.Draw(lay)
    for k, (base, amp, col) in enumerate([(0.58, 0.10, (60, 140, 150, 70)), (0.64, 0.08, (20, 90, 104, 120))]):
        pts = [(0, S)]
        for i in range(0, 101):
            x = S * i / 100
            y = S * base - S * amp * (0.6 * math.sin(i / 100 * math.pi * (1.3 + k)) ** 2
                                      + 0.4 * math.sin(i / 100 * math.pi * (3.1 + k) + k) ** 2)
            pts.append((x, y))
        pts.append((S, S))
        ld.polygon(pts, fill=col)
    ld.rectangle([0, S * 0.70, S, S], fill=(8, 58, 72, 200))
    for k in range(7):
        ry = S * (0.73 + k * 0.035)
        rx = S * (0.20 + k * 0.06)
        ld.ellipse([S / 2 - rx, ry - rx * 0.10, S / 2 + rx, ry + rx * 0.10], outline=(160, 220, 228, 45), width=4)
    img.alpha_composite(lay)
    # mặt trời vàng nhạt sau lưng
    sun = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ImageDraw.Draw(sun).ellipse([S * 0.22, S * 0.12, S * 0.78, S * 0.68], fill=GOLD + (60,))
    img.alpha_composite(sun.filter(ImageFilter.GaussianBlur(S * 0.06)))
    cut = load_cutout()
    cut = warm(cut) if colored else duotone(cut)
    ps = int(S * 0.95)
    cut = cut.resize((ps, ps), Image.LANCZOS)
    px, py = int(S * 0.063), int(S * 0.143)
    shadow = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    sh = cut.getchannel("A").point(lambda v: v * 0.55)
    shadow.paste(Image.new("RGBA", cut.size, (0, 0, 0, 255)), (px + 18, py + 18), sh)
    img.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(24)))
    img.alpha_composite(cut, (px, py))
    # vòng chữ
    band = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    bd = ImageDraw.Draw(band)
    R, r_in = S * 0.495, S * 0.395
    bd.ellipse([S / 2 - R, S / 2 - R, S / 2 + R, S / 2 + R], fill=INK + (255,))
    bd.ellipse([S / 2 - r_in, S / 2 - r_in, S / 2 + r_in, S / 2 + r_in], fill=(0, 0, 0, 0))
    img.alpha_composite(band)
    d = ImageDraw.Draw(img)
    for rr, wd in ((R - 6, 10), (r_in, 10)):
        d.ellipse([S / 2 - rr, S / 2 - rr, S / 2 + rr, S / 2 + rr], outline=GOLD, width=wd)
    mid_r = (R + r_in) / 2
    arc_text(img, "NANVAU", font(F_SANS, S * 0.062), S / 2, S / 2, mid_r - S * 0.004, 90, CREAM, S * 0.03)
    arc_text(img, "I CHING MUSIC", font(F_SANS_M, S * 0.040), S / 2, S / 2, mid_r + S * 0.018, 270, GOLD,
             S * 0.016, bottom=True)
    for ang in (0, 180):  # hai chấm phân cách
        x = S / 2 + mid_r * math.cos(math.radians(ang))
        d.ellipse([x - 12, S / 2 - 12, x + 12, S / 2 + 12], fill=GOLD)
    mask = Image.new("L", (S, S), 0)
    ImageDraw.Draw(mask).ellipse([4, 4, S - 4, S - 4], fill=255)
    out = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    out.paste(img, (0, 0), mask)
    return out.resize((size, size), Image.LANCZOS)


def caustic_bg(W, H, seed=3):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    g = (yy / H)[..., None]
    base = np.array(DEEP, np.float32) * (1 - g) + np.array(INK, np.float32) * g
    sx, sy = xx / W * 9, yy / H * 6
    c = np.sin(sx * 1.3 + 1) + np.sin(sy * 1.7 + sx * 0.4) + np.sin((sx - sy) * 1.1 + 2)
    light = np.exp(-np.abs(c) * 2.6)[..., None]
    base += np.array([140, 220, 230], np.float32) * light * 0.10 * (1 - g)
    return Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).convert("RGBA")


def banner():
    W, H = 2560, 1440
    img = caustic_bg(W, H)
    d = ImageDraw.Draw(img)
    # hàng 8 quẻ đơn (bát quái) mờ ở hai bên
    tri = [(1, 1, 1), (1, 1, 0), (1, 0, 1), (1, 0, 0), (0, 1, 1), (0, 1, 0), (0, 0, 1), (0, 0, 0)]
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ld = ImageDraw.Draw(lay)
    sx0 = (W - 1546) // 2
    spots = [(150, 0.36), (330, 0.36), (150, 0.62), (330, 0.62)]
    spots += [(W - x, y) for x, y in spots]
    for (x, yf), t in zip(spots, tri):
        bw, bh, gap = 120, 14, 16
        y0 = H * yf - (3 * bh + 2 * gap) / 2
        for i, bit in enumerate(t):
            y = y0 + (2 - i) * (bh + gap)
            col = (245, 238, 220, 34)
            if bit:
                ld.rounded_rectangle([x - bw / 2, y, x + bw / 2, y + bh], radius=7, fill=col)
            else:
                ld.rounded_rectangle([x - bw / 2, y, x - 8, y + bh], radius=7, fill=col)
                ld.rounded_rectangle([x + 8, y, x + bw / 2, y + bh], radius=7, fill=col)
    img.alpha_composite(lay)
    # vùng an toàn 1546x423 ở giữa
    sx0, sy0 = (W - 1546) // 2, (H - 423) // 2
    badge = portrait_badge(400)
    img.alpha_composite(badge, (sx0 + 40, sy0 + 12))
    fw = font(F_SANS, 150)
    spaced(d, (sx0 + 500, sy0 + 40), "NANVAU", fw, CREAM, 26, anchor_center=False)
    spaced(d, (sx0 + 506, sy0 + 222), "I CHING MUSIC", font(F_SANS_L, 54), GOLD, 20, anchor_center=False)
    d.text((sx0 + 506, sy0 + 300), "Nhạc gieo quẻ Kinh Dịch · Like water, it finds the low place",
           font=font(F_SERIF_I, 44), fill=(215, 230, 232))
    wave(d, sx0 + 506 + 380, sy0 + 392, 760, 10, GOLD, 4, cycles=3)
    return img.convert("RGB")


def sheet(assets):
    W, H = 2000, 1250
    img = Image.new("RGBA", (W, H), CREAM + (255,))
    d = ImageDraw.Draw(img)
    d.text((80, 60), "NANVAU · I Ching Music", font=font(F_SANS, 64), fill=INK)
    d.text((82, 150), "Bộ nhận diện thương hiệu · Biểu tượng: quẻ Địa Sơn Khiêm (núi ở dưới đất, cao mà ở chỗ thấp)",
           font=font(F_SERIF_I, 36), fill=(60, 80, 90))
    dark = Image.new("RGBA", (560, 560), INK + (255,))
    dark.alpha_composite(assets["mark"].resize((440, 440), Image.LANCZOS), (60, 60))
    img.alpha_composite(dark, (80, 240))
    img.alpha_composite(assets["badge"].resize((560, 560), Image.LANCZOS), (700, 240))
    img.alpha_composite(assets["badge_col"].resize((560, 560), Image.LANCZOS), (1320, 240))
    strip = Image.new("RGBA", (1800, 200), INK + (255,))
    lg = assets["ngang"]
    lg = lg.resize((int(lg.width * 140 / lg.height), 140), Image.LANCZOS)
    strip.alpha_composite(lg, (60, 30))
    img.alpha_composite(strip, (80, 840))
    for k, (name, col) in enumerate(COLORS):
        x = 80 + k * 260
        d.rounded_rectangle([x, 1070, x + 220, 1150], radius=14, fill=col, outline=(180, 170, 150), width=2)
        d.text((x, 1158), f"{name} #{'%02X%02X%02X' % col}", font=font(F_SANS_M, 22), fill=INK)
    d.text((1420, 1070), "Chữ: Montserrat (tên, nhãn)", font=font(F_SANS_M, 26), fill=INK)
    d.text((1420, 1110), "EB Garamond (câu, tựa bài)", font=font(F_SERIF, 30), fill=INK)
    return img.convert("RGB")


def main():
    os.makedirs(OUT, exist_ok=True)
    m = mark(1024)
    m.save(os.path.join(OUT, "logo_mark.png"))
    ng = logo_ngang(300)
    ng.save(os.path.join(OUT, "logo_ngang.png"))
    b = portrait_badge(1024)
    b.save(os.path.join(OUT, "logo_chan_dung.png"))
    bc = portrait_badge(1024, colored=False)
    bc.save(os.path.join(OUT, "logo_chan_dung_tong_xanh.png"))
    av = Image.new("RGB", (800, 800), INK)
    av.paste(b.resize((800, 800), Image.LANCZOS), (0, 0), b.resize((800, 800), Image.LANCZOS))
    av.save(os.path.join(OUT, "avatar_youtube.png"))
    mark(150).save(os.path.join(OUT, "watermark_youtube.png"))
    banner().save(os.path.join(OUT, "banner_youtube.png"))
    sheet({"mark": m, "badge": b, "badge_col": bc, "ngang": ng}).save(os.path.join(OUT, "bang_nhan_dien.png"))
    print("Đã tạo:", ", ".join(sorted(os.listdir(OUT))))


if __name__ == "__main__":
    main()

"""Cảnh đền chùa cổ bên hồ, vẽ bằng code, tông phim vintage.

build(W, H) -> dict các lớp cố định:
  scene   : ảnh nền phía trên mặt hồ (trời, mặt trời, núi, tháp chùa, mái chùa), float32 HxWx3
  horizon : hàng ngang mặt hồ
  front   : lớp RGBA phía trước (cây thông cổ, bờ đá), float32 HxWx4
  mist    : dải sương (2W x H) để cuộn ngang
grade(img, t, rng) : chỉnh màu phim cũ (ấm, bạc màu, hạt, bụi, xước, chớp sáng)
"""
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

SKY_TOP = (226, 206, 176)
SKY_LOW = (240, 186, 140)
SUN = (252, 226, 176)
FAR = (176, 166, 158)
MID = (138, 134, 120)
NEAR = (98, 98, 82)
WOOD = (66, 48, 38)
ROOF = (104, 56, 44)
PINE = (40, 44, 36)


def roof(d, cx, yb, w, h, curl, fill):
    d.polygon([(cx - w / 2 - curl * 0.7, yb - curl * 0.9), (cx - w / 2 + curl * 0.2, yb),
               (cx + w / 2 - curl * 0.2, yb), (cx + w / 2 + curl * 0.7, yb - curl * 0.9),
               (cx + w * 0.30, yb - h * 0.55), (cx + w * 0.22, yb - h), (cx - w * 0.22, yb - h),
               (cx - w * 0.30, yb - h * 0.55)], fill=fill)


def pagoda(d, cx, yb, w0, tiers, s):
    y = yb
    for k in range(tiers):
        w = w0 * (1 - 0.13 * k)
        bh = s * (0.05 if k == 0 else 0.032)
        d.rectangle([cx - w * 0.32, y - bh, cx + w * 0.32, y], fill=(120, 92, 70))
        for j in range(3):                       # cửa sổ
            x = cx - w * 0.2 + j * w * 0.2
            d.rectangle([x - w * 0.03, y - bh * 0.75, x + w * 0.03, y - bh * 0.2], fill=WOOD)
        y -= bh
        roof(d, cx, y, w, s * 0.03, s * 0.022, ROOF)
        y -= s * 0.026
    d.line([(cx, y), (cx, y - s * 0.07)], fill=WOOD, width=max(2, int(s * 0.006)))
    for k in range(4):
        r = s * (0.010 - k * 0.002)
        yy = y - s * 0.02 - k * s * 0.014
        d.ellipse([cx - r, yy - r, cx + r, yy + r], fill=WOOD)


def temple(d, cx, yb, w, s):
    d.rectangle([cx - w * 0.42, yb - s * 0.075, cx + w * 0.42, yb], fill=(132, 98, 72))
    for j in range(5):                           # cột
        x = cx - w * 0.38 + j * w * 0.19
        d.rectangle([x - s * 0.004, yb - s * 0.075, x + s * 0.004, yb], fill=WOOD)
    roof(d, cx, yb - s * 0.075, w, s * 0.06, s * 0.035, ROOF)
    d.rectangle([cx - w * 0.22, yb - s * 0.15, cx + w * 0.22, yb - s * 0.125], fill=(120, 90, 68))
    roof(d, cx, yb - s * 0.125, w * 0.62, s * 0.05, s * 0.03, ROOF)
    d.rectangle([cx - w * 0.5, yb, cx + w * 0.5, yb + s * 0.012], fill=(150, 140, 125))   # nền đá


def ridge(d, W, base, amp, freq, phase, fill, H):
    pts = [(0, H)]
    for i in range(0, 241):
        x = W * i / 240
        u = i / 240
        y = base - amp * (0.55 * math.sin(u * math.pi * freq + phase) ** 2
                          + 0.30 * math.sin(u * math.pi * freq * 2.3 + phase * 1.7) ** 2
                          + 0.15 * math.sin(u * math.pi * freq * 5.1 + phase * 0.3) ** 2)
        pts.append((x, y))
    pts.append((W, H))
    d.polygon(pts, fill=fill)


def pine(d, x0, y0, s, W, H):
    """Cây thông cổ: thân cong từ góc dưới trái, tán dẹt nhiều tầng."""
    pts = [(x0 + s * 0.06 * math.sin(k / 5.0) + k * s * 0.007, y0 - k * s * 0.03) for k in range(26)]
    for k in range(len(pts) - 1):
        wdt = int(s * (0.055 - k * 0.0018))
        d.line([pts[k], pts[k + 1]], fill=PINE, width=max(4, wdt))
        r = wdt / 2
        d.ellipse([pts[k][0] - r, pts[k][1] - r, pts[k][0] + r, pts[k][1] + r], fill=PINE)
    rng = np.random.default_rng(5)
    for (bx, by), length, side in [(pts[10], 0.20, 1), (pts[15], 0.16, -0.5), (pts[19], 0.22, 1),
                                    (pts[23], 0.14, 1), (pts[25], 0.12, -0.6)]:
        ex, ey = bx + side * s * length, by - s * 0.03
        d.line([(bx, by), ((bx + ex) / 2, by - s * 0.045), (ex, ey)], fill=PINE, width=int(s * 0.016), joint="curve")
        for c in range(7):
            cx = bx + (ex - bx) * (0.35 + c * 0.11) + rng.uniform(-1, 1) * s * 0.02
            cy = by + (ey - by) * (0.35 + c * 0.11) - rng.uniform(0, 1) * s * 0.02
            rx, ry = s * rng.uniform(0.04, 0.07), s * rng.uniform(0.012, 0.02)
            d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=PINE)


def build(W, H):
    SS = 2
    w, h = W * SS, H * SS
    s = min(w, h)
    horizon = int(h * 0.64)
    yy = np.linspace(0, 1, h)[:, None, None]
    sky = np.array(SKY_TOP, np.float32) * (1 - yy) + np.array(SKY_LOW, np.float32) * yy
    sky = np.repeat(sky, w, axis=1)
    img = Image.fromarray(sky.astype(np.uint8)).convert("RGBA")
    sun = Image.new("RGBA", (w, h), SUN + (0,))
    sx, sy = w * 0.63, h * 0.40
    ImageDraw.Draw(sun).ellipse([sx - s * 0.06, sy - s * 0.06, sx + s * 0.06, sy + s * 0.06], fill=SUN + (255,))
    glow = Image.new("RGBA", (w, h), SUN + (0,))
    ImageDraw.Draw(glow).ellipse([sx - s * 0.3, sy - s * 0.3, sx + s * 0.3, sy + s * 0.3], fill=SUN + (90,))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(s * 0.08)))
    img.alpha_composite(sun.filter(ImageFilter.GaussianBlur(s * 0.004)))
    lay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    ridge(d, w, h * 0.50, h * 0.20, 1.6, 0.4, FAR + (255,), horizon + 2)
    img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(3)))
    haze = Image.new("RGBA", (w, h), SKY_LOW + (0,))
    hz = np.zeros((h, w, 4), np.uint8)
    hz[..., :3] = SKY_LOW
    hz[..., 3] = (np.clip(1 - np.abs(np.arange(h) - h * 0.52)[:, None] / (h * 0.10), 0, 1) * 120).astype(np.uint8)
    img.alpha_composite(Image.fromarray(hz))
    lay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    ridge(d, w, h * 0.58, h * 0.16, 2.2, 1.9, MID + (255,), horizon + 2)
    d.ellipse([w * 0.14, h * 0.47, w * 0.46, h * 0.66], fill=MID + (255,))     # đồi chùa
    pagoda(d, w * 0.30, h * 0.48, s * 0.12, 7, s)
    ridge(d, w, horizon, h * 0.06, 3.0, 0.8, NEAR + (255,), horizon + 2)
    temple(d, w * 0.78, horizon - h * 0.012, s * 0.30, s)
    d.rectangle([0, horizon, w, h], fill=(0, 0, 0, 0))
    img.alpha_composite(lay)
    scene = np.asarray(img.convert("RGB").resize((W, H), Image.LANCZOS)).astype(np.float32)

    front = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(front)
    pine(d, w * 0.04, h * 1.02, s, w, h)
    d.ellipse([-w * 0.1, h * 0.90, w * 0.25, h * 1.15], fill=(58, 56, 46, 255))      # bờ đá
    d.ellipse([w * 0.86, h * 0.92, w * 1.15, h * 1.12], fill=(62, 58, 48, 255))
    front = np.asarray(front.resize((W, H), Image.LANCZOS)).astype(np.float32) / 255

    rng = np.random.default_rng(11)
    n = rng.standard_normal((H // 8, W // 4))
    m = Image.fromarray(((n - n.min()) / (n.max() - n.min()) * 255).astype(np.uint8))
    m = m.resize((W * 2, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(18))
    mist = np.asarray(m).astype(np.float32) / 255
    band = np.exp(-((np.arange(H) - H * 0.58) / (H * 0.07)) ** 2)[:, None]
    band += 0.6 * np.exp(-((np.arange(H) - H * 0.40) / (H * 0.05)) ** 2)[:, None]
    mist = np.clip((mist - 0.35) * 2.2, 0, 1) * band
    return dict(scene=scene, horizon=horizon // SS, front=front, mist=mist.astype(np.float32),
                sun=(sx / SS, sy / SS))


def reflect(scene, horizon, t, H, W):
    """Bóng phản chiếu trên mặt hồ, gợn theo thời gian."""
    rows = np.arange(horizon, H)
    depth = (rows - horizon) / max(1, H - horizon)
    src = np.clip(2 * horizon - rows - 1, 0, horizon - 1)
    src = np.clip(src + (np.sin(rows * 0.9 + t * 2.0) * 1.5 * depth).astype(int), 0, horizon - 1)
    shift = (np.sin(rows * 0.35 + t * 1.3) * (2 + 10 * depth)).astype(int)
    cols = (np.arange(W)[None, :] + shift[:, None]) % W
    refl = scene[src[:, None], cols]
    tint = np.array([0.62, 0.66, 0.66], np.float32)
    refl = refl * tint * (0.95 - 0.35 * depth[:, None, None]) + np.array([22, 30, 32], np.float32) * depth[:, None, None]
    return refl


def grade(img, t, rng, W, H, vign):
    lum = img @ np.array([0.3, 0.59, 0.11], np.float32)
    img = img * 0.72 + lum[..., None] * 0.28                       # bạc màu
    img = img * np.array([1.05, 0.99, 0.86], np.float32) + np.array([16, 10, 2], np.float32)   # ấm, nâng đen
    img = 255 * (0.5 + 0.92 * (img / 255 - 0.5))                    # giảm tương phản
    leak_x = W * (0.85 + 0.12 * math.sin(t * 0.13))
    yy, xx = np.ogrid[0:H, 0:W]
    leak = np.exp(-(((xx - leak_x) / (W * 0.25)) ** 2 + ((yy - H * 0.15) / (H * 0.5)) ** 2))
    img += leak[..., None] * np.array([60, 26, 0], np.float32) * (0.6 + 0.4 * math.sin(t * 0.7) ** 2)
    img *= vign
    img *= 1 + 0.018 * math.sin(t * 23.0) + rng.normal(0, 0.008)  # chớp sáng
    small = rng.normal(0, 1, (H // 2, W // 2)).astype(np.float32)
    grain = np.repeat(np.repeat(small, 2, 0), 2, 1)[:H, :W]
    img += grain[..., None] * 7
    for _ in range(int(rng.integers(0, 4))):                        # bụi
        x, y, r = rng.integers(0, W), rng.integers(0, H), rng.integers(1, 3)
        img[max(0, y - r):y + r, max(0, x - r):x + r] *= 0.55
    if rng.random() < 0.08:                                         # vết xước
        x = int(rng.integers(0, W))
        img[:, x:x + 1] = img[:, x:x + 1] * 0.7 + 60
    return img

"""Video nhạc ngủ kiểu "Quan" (ngắm nhìn): một khung cảnh đứng yên như núi (Thuần Cấn),
chỉ có ánh sáng, gió, nước đổi dần, như gió đi trên mặt đất (Phong Địa Quan).

Ý từ quẻ gieo ngày 09/12/2026: Thuần Cấn, hào 3 và 5 động, biến Phong Địa Quan; hỗ Khảm, Chấn.
  Cấn (núi, dừng)    -> máy quay không đi đâu, không cắt cảnh, nét phẳng sạch, không hạt
  hào 3 (đừng gượng) -> tĩnh mà không chết: mây, sương, nước, đom đóm vẫn thở
  hào 5 (lời có thứ tự) -> chữ chỉ hiện lúc đầu, sau đó chỉ còn logo nhỏ
  Quan (ngắm, gió trên đất) -> cái hấp dẫn là trời đổi: chiều vàng -> hoàng hôn -> chạng vạng -> đêm trăng
  hỗ Khảm (nước)     -> mặt hồ phản chiếu, gợn theo từng nốt nhạc
  hỗ Chấn (thức dậy) -> thỉnh thoảng một bất ngờ nhỏ: đèn chùa thắp dần, sao băng, thuyền đèn qua hồ

Dùng: python3 canh_dem.py <thư_mục>/que.json [số_bài]   (không có số_bài: làm hết)
"""
import json
import math
import os
import subprocess
import sys
import tempfile
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import canh_chua as C
import lam_video as V

FPS = 24
# mốc thời gian (tỉ lệ độ dài video) -> bảng màu
KEYS = [
    (0.00, dict(top=(222, 204, 178), low=(244, 192, 146), far=(178, 168, 160), mid=(140, 134, 122),
                near=(100, 98, 84), front=(42, 44, 38), bld=(128, 90, 70), roof=(110, 58, 44))),
    (0.10, dict(top=(118, 108, 150), low=(246, 152, 104), far=(152, 122, 138), mid=(112, 92, 108),
                near=(78, 66, 78), front=(34, 30, 36), bld=(104, 72, 70), roof=(92, 48, 46))),
    (0.20, dict(top=(40, 50, 92), low=(118, 100, 142), far=(86, 86, 122), mid=(62, 62, 94),
                near=(42, 44, 68), front=(20, 22, 32), bld=(58, 54, 74), roof=(52, 40, 56))),
    (0.32, dict(top=(10, 16, 38), low=(30, 42, 74), far=(42, 50, 80), mid=(30, 37, 62),
                near=(21, 26, 44), front=(9, 11, 19), bld=(34, 36, 56), roof=(30, 28, 44))),
    (1.00, dict(top=(6, 10, 28), low=(22, 32, 60), far=(36, 44, 72), mid=(26, 32, 56),
                near=(18, 22, 40), front=(8, 10, 17), bld=(30, 32, 50), roof=(26, 24, 40))),
]


def pal(u):
    for (u0, a), (u1, b) in zip(KEYS, KEYS[1:]):
        if u <= u1:
            f = (u - u0) / (u1 - u0)
            f = f * f * (3 - 2 * f)
            return {k: np.array(a[k], np.float32) * (1 - f) + np.array(b[k], np.float32) * f for k in a}
    return {k: np.array(v, np.float32) for k, v in KEYS[-1][1].items()}


def night(u):
    return float(np.clip((u - 0.12) / 0.18, 0, 1))


def masks(W, H):
    """Vẽ các lớp thành mặt nạ trắng đen để tô màu theo giờ."""
    SS = 2
    w, h = W * SS, H * SS
    s = min(w, h)
    hz = int(h * 0.64)
    out = {}

    def new():
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        return im, ImageDraw.Draw(im)

    def put(name, im, blur=0):
        if blur:
            im = im.filter(ImageFilter.GaussianBlur(blur))
        a = np.asarray(im.resize((W, H), Image.LANCZOS)).astype(np.float32) / 255
        out[name] = a
    im, d = new(); C.ridge(d, w, h * 0.50, h * 0.20, 1.6, 0.4, (255, 255, 255, 255), hz + 2); put("far", im, 3)
    im, d = new()
    C.ridge(d, w, h * 0.58, h * 0.16, 2.2, 1.9, (255, 255, 255, 255), hz + 2)
    d.ellipse([w * 0.14, h * 0.47, w * 0.46, h * 0.66], fill=(255, 255, 255, 255))
    put("mid", im)
    # tháp, chùa: vẽ bằng màu "mã" để tách mái (xanh lá), cửa (xanh dương), thân (màu khác)
    C.WOOD, C.ROOF = (0, 0, 255), (0, 255, 0)

    def building(tag, draw):
        im, d = new()
        draw(d)
        a = np.asarray(im.resize((W, H), Image.LANCZOS)).astype(np.float32) / 255
        r, g, b, al = a[..., 0], a[..., 1], a[..., 2], a[..., 3]
        roof_ = al * np.clip((g - r - b) * 2, 0, 1)
        win_ = al * np.clip((b - r - g) * 2, 0, 1)
        out[tag + "roof"] = roof_
        out[tag + "win"] = win_
        out[tag + "bld"] = np.clip(al - roof_ - win_, 0, 1)
    building("a_", lambda d: C.pagoda(d, w * 0.30, h * 0.48, s * 0.12, 7, s))
    im, d = new(); C.ridge(d, w, hz, h * 0.06, 3.0, 0.8, (255, 255, 255, 255), hz + 2)
    d.rectangle([0, hz, w, h], fill=(0, 0, 0, 0)); put("near", im)
    building("b_", lambda d: C.temple(d, w * 0.78, hz - h * 0.012, s * 0.30, s))
    im, d = new()
    C.PINE = (255, 255, 255)
    C.pine(d, w * 0.04, h * 1.02, s, w, h)
    d.ellipse([-w * 0.1, h * 0.90, w * 0.25, h * 1.15], fill=(255, 255, 255, 255))
    d.ellipse([w * 0.86, h * 0.92, w * 1.15, h * 1.12], fill=(255, 255, 255, 255))
    put("front", im)
    out = {k: (v[..., 3] if v.ndim == 3 else v)[..., None].astype(np.float32) for k, v in out.items()}
    return out, hz // SS


S = {}


def setup(qjson, idx, W, H):
    V.setup(qjson, idx, W, H)
    S.update(V.S)
    S["M"], S["hz"] = masks(W, H)
    rng = np.random.default_rng(7)
    S["stars"] = np.stack([rng.uniform(0, W, 220), rng.uniform(0, H * 0.55, 220) ** 1.0,
                           rng.uniform(0.6, 1.8, 220), rng.uniform(0, 6.28, 220)], 1)
    S["mist"] = V.S["canh"]["mist"]
    S["flies"] = np.stack([rng.uniform(0, 1, 28), rng.uniform(0, 6.28, 28), rng.uniform(0.2, 0.5, 28),
                           rng.uniform(0, 6.28, 28)], 1)
    yy = np.mgrid[0:H, 0:W][0].astype(np.float32)
    S["gy"] = (yy / max(1, S["hz"]))[..., None].clip(0, 1)
    ys, xs = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((xs - W / 2) / (W / 2)) ** 2 + ((ys - H / 2) / (H / 2)) ** 2)
    S["vign"] = np.clip(1.12 - 0.35 * r ** 2, 0.55, 1)[..., None].astype(np.float32)
    S["hex_night"] = V.hexagram_layer(S["info"]["main"]["bits"], S["info"]["moving"], W, H,
                                      min(W, H) * 0.20, 0.20, True)


def glow(d, x, y, r, col, a):
    for k in range(6):
        rr = r * (1 + 0.6 * (5 - k))
        d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=col + (int(255 * a * (0.05 + 0.19 * k / 5) if k < 5 else 255 * a),))


def blend(img, lay):
    a = np.asarray(lay).astype(np.float32) / 255
    return img * (1 - a[..., 3:4]) + a[..., :3] * 255 * a[..., 3:4]


def sky_pos(u):
    sun_u = float(np.clip(u / 0.12, 0, 1))
    mu = float(np.clip((u - 0.15) / 0.55, 0, 1))
    W, H = S["W"], S["H"]
    return (sun_u, W * 0.63, H * (0.40 + 0.20 * sun_u), mu, W * (0.80 - 0.10 * mu),
            H * (0.62 - 0.44 * math.sin(mu * math.pi / 2)))


def plate(t):
    """Phần đổi chậm (vẽ lại mỗi nửa giây): trời, sao, mặt trời, trăng, núi, chùa, sương; lớp phủ trên cùng."""
    W, H = S["W"], S["H"]
    u = t / S["dur"]
    P, n, M, sc = pal(u), night(u), S["M"], min(W, H)
    sun_u, sx, sy, mu, mx, my = sky_pos(u)
    img = P["top"] * (1 - S["gy"]) + P["low"] * S["gy"]
    if n > 0:
        st = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(st)
        for x, y, r, ph in S["stars"]:
            a = n * (0.55 + 0.45 * math.sin(t * 0.5 + ph))
            d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 250, 230, int(210 * a)))
        img = blend(img, st)
    gl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(gl)
    if sun_u < 1:
        d.ellipse([sx - sc * 0.25, sy - sc * 0.25, sx + sc * 0.25, sy + sc * 0.25], fill=(255, 220, 160, int(90 * (1 - sun_u))))
    if mu > 0:
        d.ellipse([mx - sc * 0.16, my - sc * 0.16, mx + sc * 0.16, my + sc * 0.16], fill=(220, 226, 240, int(60 * min(1, mu * 4))))
    img = blend(img, gl.filter(ImageFilter.GaussianBlur(sc * 0.06)))
    disc = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(disc)
    if sun_u < 1:
        r = sc * 0.05
        d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(255, 228, 176, int(255 * (1 - sun_u * 0.5))))
    if mu > 0:
        r = sc * 0.034
        d.ellipse([mx - r, my - r, mx + r, my + r], fill=(250, 246, 228, int(255 * min(1, mu * 4))))
    img = blend(img, disc.filter(ImageFilter.GaussianBlur(1.5)))
    lights = float(np.clip((u - 0.10) / 0.12, 0, 1))
    win_col = P["bld"] * 0.6 * (1 - lights) + np.array([255, 196, 110], np.float32) * lights
    for name in ("far", "mid", "a_", "near", "b_"):
        if name.endswith("_"):
            for part, col in (("bld", P["bld"]), ("roof", P["roof"]), ("win", win_col if name == "a_" else P["bld"] * 0.8)):
                m = M[name + part]
                img = img * (1 - m) + col * m
        else:
            img = img * (1 - M[name]) + P[name] * M[name]
    off = int(t * 3) % W
    mist = S["mist"][:, off:off + W][..., None]
    img = img * (1 - 0.35 * mist) + (P["low"] * 0.6 + 48 * (1 - n)) * 0.35 * mist
    # lớp phủ trên: thông, quẻ, chữ, viền tối, logo  ->  img_cuối = img * A + B
    A = np.ones((H, W, 1), np.float32)
    B = np.zeros((H, W, 3), np.float32)

    def over(col, a):
        nonlocal A, B
        A = A * (1 - a)
        B = B * (1 - a) + col * a
    intro_a, intro_b = S["sections"][0][1], S["sections"][0][2]
    step = (intro_b - intro_a) / 6.5
    nl = int(np.clip((t - intro_a) / step, 0, 6))
    hx = S["hex_main"]
    if t < intro_b and nl < 6:
        lay = hx[nl] + (hx[nl + 1] - hx[nl]) * (((t - intro_a) / step) % 1)
    else:
        lay = hx[6]
    over(lay[..., :3] * 255 * (1 - n) + np.array([236, 214, 160], np.float32) * n,
         lay[..., 3:4] * (0.8 if t < intro_b else 0.42) * (1 - 0.5 * n))
    if t < intro_b + 2:
        tl = S["title"]
        over(tl[..., :3] * 255, tl[..., 3:4] * float(np.clip((t - 1.5) / 2, 0, 1) * np.clip((intro_b + 2 - t) / 2, 0, 1)))
    over(P["front"], M["front"])
    A, B = A * S["vign"], B * S["vign"]
    wa = S["wm"][..., 3:4]
    A, B = A * (1 - wa), B * (1 - wa) + S["wm"][..., :3] * 255 * wa
    return img[:S["hz"]].copy(), A, B, P, n, lights


def frame(fi):
    t = fi / FPS
    W, H = S["W"], S["H"]
    hz = S["hz"]
    u = t / S["dur"]
    intro_b = S["sections"][0][2]
    period = 4 if t < intro_b + 3 else 12
    key = fi // period
    if S.get("key") != key:
        S["key"] = key
        S["plate"] = plate(key * period / FPS)
    upper, A, B, P, n, lights = S["plate"]
    sun_u, sx, sy, mu, mx, my = sky_pos(u)
    sc = min(W, H)
    rng = np.random.default_rng(fi)
    img = np.empty((H, W, 3), np.float32)
    img[:hz] = upper
    img[hz:] = C.reflect(upper, hz, t, H, W) * (1.15 - 0.25 * n) + P["low"] * 0.10

    fx = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(fx)
    lx, la = (sx, 1 - sun_u) if sun_u < 1 else (mx, min(1, mu * 3))
    for _ in range(22):                                  # vệt nắng / trăng trên nước
        y = hz + 4 + rng.uniform(0, 1) ** 1.6 * (H - hz) * 0.8
        x = lx + rng.normal(0, 10 + (y - hz) * 0.22)
        ln = rng.uniform(4, 13)
        d.line([(x - ln, y), (x + ln, y)], fill=(255, 238, 205, int(rng.uniform(50, 140) * la)), width=1)
    mel = S["melody"]                                    # gợn nước theo nốt nhạc
    if len(mel):
        for nt, p, v in mel[(mel[:, 0] <= t) & (mel[:, 0] > t - 4.0)]:
            age = t - nt
            x = W * (0.18 + 0.66 * ((p * 0.618) % 1))
            y = hz + (H - hz) * (0.15 + 0.6 * ((p * 0.377 + nt * 0.13) % 1))
            r = sc * (0.01 + 0.15 * (age / 4.0) ** 0.6)
            al = int(150 * (v / 127) * (1 - age / 4.0) ** 1.5)
            d.ellipse([x - r, y - r * 0.2, x + r, y + r * 0.2], outline=(240, 232, 210, al), width=2)
    for bt in S["bowls"]:                                # chuông chùa: quầng sáng
        age = t - bt
        if 0 <= age < 8:
            cx, cy = (sx, sy) if sun_u < 1 else (mx, my)
            r = sc * (0.06 + 0.3 * age / 8)
            d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(255, 236, 196, int(70 * (1 - age / 8))), width=2)
    if lights > 0:                                       # đèn lồng dưới mái chùa và bóng dưới nước
        fl = lights * (0.85 + 0.15 * math.sin(t * 2.3))
        for lxp in (0.70, 0.86):
            x, y = W * lxp, hz - sc * 0.052
            glow(d, x, y, 3.2, (255, 190, 110), fl)
            glow(d, x, 2 * hz - y + 4, 3.0, (255, 190, 110), fl * 0.45)
    if n > 0.8:                                          # sao băng: khoảng 6 phút một lần
        k = int(t // 370)
        r2 = np.random.default_rng(k + 99)
        t0 = k * 370 + r2.uniform(30, 300)
        if 0 <= t - t0 < 1.2:
            f = (t - t0) / 1.2
            x0, y0 = r2.uniform(0.15, 0.85) * W, r2.uniform(0.05, 0.25) * H
            x1, y1 = x0 + 240 * f, y0 + 90 * f
            d.line([(x1 - 70, y1 - 26), (x1, y1)], fill=(255, 250, 235, int(230 * (1 - f))), width=2)
    if u < 0.2:                                          # chim bay về tổ
        ph = (t % 40.0) / 40.0
        if ph < 0.5:
            fx0 = W * (1.05 - ph / 0.5 * 1.2)
            col = tuple(int(c * 0.6) for c in P["front"]) + (int(200 * (1 - u / 0.2)),)
            for k in range(5):
                bx, by = fx0 + k * 22 + (k % 2) * 8, H * 0.24 + k * 9 + 3 * math.sin(t * 6 + k)
                wing = 5 * math.sin(t * 9 + k)
                d.line([(bx - 7, by - wing), (bx, by), (bx + 7, by - wing)], fill=col, width=2)
    if u > 0.12:                                         # thuyền đèn qua hồ: 11 phút một lần
        k = int(t // 660)
        tb = k * 660 + 200
        if 0 <= t - tb < 90:
            f = (t - tb) / 90
            bx, by = W * (1.08 - 1.16 * f), hz + (H - hz) * 0.42
            hull = tuple(int(c) for c in P["front"] * 1.3) + (255,)
            d.polygon([(bx - 34, by), (bx + 34, by), (bx + 26, by + 9), (bx - 26, by + 9)], fill=hull)
            d.arc([bx - 16, by - 18, bx + 16, by + 4], 180, 360, fill=hull, width=4)
            d.line([(bx + 20, by), (bx + 20, by - 26)], fill=hull, width=2)
            glow(d, bx + 20, by - 28, 2.6, (255, 200, 120), 0.9 * lights)
            glow(d, bx + 20, by + 24, 2.4, (255, 200, 120), 0.35 * lights)
    if n > 0.3:                                          # đom đóm
        for bx_, ph0, spd, ph1 in S["flies"]:
            a = (n - 0.3) / 0.7 * max(0.0, math.sin(t * 0.9 + ph1 * 3)) ** 2
            if a > 0.02:
                x = W * (0.02 + 0.35 * ((bx_ + 0.03 * math.sin(t * spd + ph0)) % 1))
                y = H * (0.62 + 0.25 * (0.5 + 0.5 * math.sin(t * spd * 0.7 + ph1)))
                glow(d, x, y, 1.6, (220, 255, 150), a)
    img = blend(img, fx)
    img = img * A + B
    img *= min(1.0, t / 3.0, max(0.0, (S["dur"] - t) / 12.0))
    return np.clip(img, 0, 255).astype(np.uint8).tobytes()


def worker(args):
    qjson, idx, W, H, f0, f1, out, dur = args
    if not S:
        setup(qjson, idx, W, H)
    S["dur"] = dur
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "23",
                          "-tune", "animation", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for fi in range(f0, f1):
        p.stdin.write(frame(fi))
    p.stdin.close()
    p.wait()
    return out


def make(qjson, idx, W=1280, H=720, limit=None):
    d = os.path.dirname(os.path.abspath(qjson))
    s = json.load(open(qjson))["songs"][idx]
    audio = os.path.join(d, s["file"])
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                audio], capture_output=True, text=True).stdout)
    nf = int((limit or dur) * FPS)
    nproc = os.cpu_count() or 2
    njobs = nproc * 6
    with tempfile.TemporaryDirectory() as tmp:
        cuts = np.linspace(0, nf, njobs + 1).astype(int)
        jobs = [(qjson, idx, W, H, int(cuts[k]), int(cuts[k + 1]), os.path.join(tmp, f"p{k:03d}.mp4"), dur)
                for k in range(njobs)]
        with Pool(nproc) as pool:
            parts = pool.map(worker, jobs, chunksize=1)
        lst = os.path.join(tmp, "list.txt")
        open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
        out = os.path.join(d, os.path.splitext(s["file"])[0] + ".mp4")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-i", audio,
                        "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest",
                        "-movflags", "+faststart", out], check=True)
    return out


if __name__ == "__main__":
    q = sys.argv[1]
    n = len(json.load(open(q))["songs"])
    ids = [int(sys.argv[2]) - 1] if len(sys.argv) > 2 else range(n)
    for i in ids:
        print("Video:", make(q, i), flush=True)
    print("XONG", flush=True)

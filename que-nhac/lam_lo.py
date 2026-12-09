#!/usr/bin/env python3
"""Làm một lô nhạc Kinh Dịch cho kênh NANVAU · I Ching Music.

1. Gieo quẻ định số bài: số bài = số Tiên Thiên của thượng quái
   (Càn 1, Đoài 2, Ly 3, Chấn 4, Tốn 5, Khảm 6, Cấn 7, Khôn 8).
2. Mỗi bài gieo một quẻ, làm nhạc hòa tấu (gieo_que_hoa_tau), video có logo
   (lam_video), ảnh thumbnail, và tiêu đề + mô tả YouTube (youtube.md).

Mặc định là kiểu cổ phong (nhạc cụ xưa, cảnh đền chùa, màu phim cũ); thêm --hien-dai để làm kiểu cũ.
Tiêu đề, mô tả có đủ 7 thứ tiếng: Việt, Anh, Trung, Nhật, Hàn, Pháp, Đức.

Chạy: python3 lam_lo.py [thư_mục_ra]          (--khong-video: chỉ làm nhạc, thumbnail, mô tả)
Làm lại lô cũ theo đúng quẻ đã gieo: python3 lam_lo.py --tu <thư_mục>/que.json
"""
import datetime
import json
import os
import secrets
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "nanvau"))

import gieo_que_hoa_tau as H                      # noqa: E402
import lam_video as V                             # noqa: E402
import tao_thuong_hieu as B                       # noqa: E402
from gieo_que_lam_nhac import TRI_IMAGE, cast, read_cast, draw, slug  # noqa: E402
from ten_que_en import EN, TRI_EN, TIEN_THIEN     # noqa: E402
from ten_que_da_ngu import titles_descs, ZH       # noqa: E402
import canh_chua as C                             # noqa: E402
import numpy as np                                # noqa: E402

SEC_EN = {"intro": "Intro", "verse1": "Verse", "chorus1": "Chorus", "verse2": "Verse II",
          "chorus2": "Chorus II", "bridge": "Stillness", "chorus3": "Final Chorus", "outro": "Outro"}
INST_EN = {"Piano": "Piano", "Sáo trúc": "Bamboo Flute", "Guitar thép": "Steel Guitar",
           "Đàn tranh": "Zither (Đàn Tranh)", "Sáo bè": "Pan Flute", "Đàn nhị": "Two-string Fiddle (Đàn Nhị)",
           "Guitar nylon": "Nylon Guitar", "Đàn t'rưng": "Bamboo Xylophone (T'rưng)", "Kèn cor": "French Horn",
           "Clarinet": "Clarinet", "Oboe": "Oboe", "Dây gảy pizzicato": "Pizzicato Strings", "Đàn hạc": "Harp",
           "Cello": "Cello", "Sáo dọc trầm": "Shakuhachi", "Bassoon": "Bassoon",
           "Chuông glockenspiel": "Glockenspiel", "Kalimba": "Kalimba", "Celesta": "Celesta",
           "Trống thép": "Steel Drum", "Hộp nhạc": "Music Box", "Vibraphone": "Vibraphone",
           "Chuông ống": "Tubular Bells", "Ocarina": "Ocarina", "Hợp xướng": "Choir", "Pad ấm": "Warm Pad",
           "Pad pha lê": "Glass Pad", "Dàn dây": "Strings", "Pad hào quang": "Halo Pad",
           "Dàn dây chậm": "Slow Strings", "Hợp xướng ngân": "Choir Oohs", "Pad đất": "Earth Pad",
           "Dàn hợp xướng": "Choir", "Đàn tam thập lục": "Hammered Dulcimer (Tam Thập Lục)",
           "Kèn bầu": "Vietnamese Oboe (Kèn Bầu)", "Chuông nhỏ": "Temple Bells", "Đàn nguyệt": "Moon Lute (Đàn Nguyệt)",
           "Tiêu (sáo dọc)": "Vertical Bamboo Flute (Tiêu)", "Mõ gỗ": "Wooden Fish (Mõ)", "Chuông gió": "Wind Chimes"}


def ts(sec):
    return f"{int(sec) // 60}:{int(sec) % 60:02d}"


KAI = "/usr/share/fonts/truetype/arphic/ukai.ttc"


def thumbnail_co(info, path, sub=None):
    W, Hh = 1280, 720
    L = C.build(W, Hh)
    img = L["scene"].copy()
    img[L["horizon"]:] = C.reflect(L["scene"], L["horizon"], 0.0, Hh, W)
    fr = L["front"]
    img = img * (1 - fr[..., 3:4]) + fr[..., :3] * 255 * fr[..., 3:4]
    yy, xx = np.mgrid[0:Hh, 0:W]
    vign = np.clip(1.1 - 0.45 * np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - Hh / 2) / (Hh / 2)) ** 2) ** 1.8, 0.3, 1)
    img = C.grade(img, 3.0, np.random.default_rng(1), W, Hh, vign[..., None].astype(np.float32))
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert("RGBA")
    shade = Image.new("RGBA", (W, Hh), (0, 0, 0, 0))
    ImageDraw.Draw(shade).rectangle([0, int(Hh * 0.60), W, Hh], fill=(20, 14, 10, 120))
    im.alpha_composite(shade.filter(ImageFilter.GaussianBlur(40)))
    m = info["main"]
    d = ImageDraw.Draw(im)
    bw, bh, gap, x, y0 = 150, 15, 13, 640, 70
    for i, b in enumerate(m["bits"]):
        y = y0 + (5 - i) * (bh + gap)
        col = (150, 60, 40) if i in info["moving"] else (62, 44, 34)
        if b:
            d.rounded_rectangle([x - bw / 2, y, x + bw / 2, y + bh], radius=7, fill=col)
        else:
            d.rounded_rectangle([x - bw / 2, y, x - 10, y + bh], radius=7, fill=col)
            d.rounded_rectangle([x + 10, y, x + bw / 2, y + bh], radius=7, fill=col)
    title = EN[m["num"]]
    f1 = B.font(B.F_SERIF, 84 if len(title) <= 18 else 66)
    tag = sub or f"I CHING · HEXAGRAM {m['num']} · ANCIENT TEMPLE MUSIC"
    for txt, fnt, y, col in [(title, f1, 455, (250, 238, 214)),
                             (tag, B.font(B.F_SANS_M, 24), 625, (232, 194, 122))]:
        w = d.textlength(txt, font=fnt)
        d.text(((W - w) / 2 + 2, y + 2), txt, font=fnt, fill=(20, 12, 8, 170))
        d.text(((W - w) / 2, y), txt, font=fnt, fill=col)
    # tên Việt (chữ nghiêng) · tên Hán (chữ khải, nét bút lông)
    fv, fz = B.font(B.F_SERIF_I, 44), ImageFont.truetype(KAI, 46)
    vi, zh, sep = m["name"], ZH[m["num"]], "   ·   "
    wv, ws, wz = d.textlength(vi, font=fv), d.textlength(sep, font=fv), d.textlength(zh, font=fz)
    x0 = (W - wv - ws - wz) / 2
    for dx, txt, fnt, yy in ((0, vi, fv, 560), (wv, sep, fv, 560), (wv + ws, zh, fz, 562)):
        d.text((x0 + dx + 2, yy + 2), txt, font=fnt, fill=(20, 12, 8, 170))
        d.text((x0 + dx, yy), txt, font=fnt, fill=(236, 214, 180))
    badge = B.portrait_badge(118)
    im.alpha_composite(badge, (W - 140, 22))
    lg = Image.open(os.path.join(HERE, "..", "nanvau", "brand", "logo_ngang.png"))
    lg = lg.resize((int(lg.width * 34 / lg.height), 34), Image.LANCZOS)
    im.alpha_composite(lg, (24, Hh - 56))
    im.convert("RGB").save(path, quality=92)


def thumbnail(info, path):
    W, Hh = 1280, 720
    img = B.caustic_bg(W, Hh)
    m = info["main"]
    lay = Image.new("RGBA", (W, Hh), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    bw, bh, gap = 300, 30, 26
    y0 = (Hh - (6 * bh + 5 * gap)) / 2
    for i, b in enumerate(m["bits"]):
        y = y0 + (5 - i) * (bh + gap)
        col = B.GOLD if i in info["moving"] else B.CREAM
        x = 330
        if b:
            d.rounded_rectangle([x - bw / 2, y, x + bw / 2, y + bh], radius=bh / 2, fill=col)
        else:
            d.rounded_rectangle([x - bw / 2, y, x - 18, y + bh], radius=bh / 2, fill=col)
            d.rounded_rectangle([x + 18, y, x + bw / 2, y + bh], radius=bh / 2, fill=col)
    img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(14)))
    img.alpha_composite(lay)
    d = ImageDraw.Draw(img)
    x0 = 560
    B.spaced(d, (x0, 150), f"I CHING  ·  HEXAGRAM {m['num']}", B.font(B.F_SANS_M, 30), B.GOLD, 6,
             anchor_center=False)
    title = EN[m["num"]]
    size = 92 if len(title) <= 16 else (76 if len(title) <= 22 else 62)
    d.text((x0, 200), title, font=B.font(B.F_SERIF, size), fill=B.CREAM)
    d.text((x0, 200 + size + 20), f"{m['name']}", font=B.font(B.F_SERIF_I, 52), fill=(215, 232, 235))
    insts = f"{INST_EN[info['inst']['hook'][0]]} · {INST_EN[info['inst']['lead'][0]]}"
    d.text((x0, 200 + size + 100), insts, font=B.font(B.F_SANS_M, 28), fill=B.GOLD)
    B.wave(d, x0 + 260, 200 + size + 165, 520, 8, B.GOLD, 3, cycles=2.5)
    badge = B.portrait_badge(190)
    img.alpha_composite(badge, (W - 220, Hh - 220))
    lg = Image.open(os.path.join(HERE, "..", "nanvau", "brand", "logo_ngang.png"))
    lg = lg.resize((int(lg.width * 58 / lg.height), 58), Image.LANCZOS)
    img.alpha_composite(lg, (40, Hh - 90))
    img.convert("RGB").save(path, quality=92)


def youtube_text(info, fn, cast_time):
    m, c = info["main"], info["changed"]
    lead, hook = info["inst"]["lead"][0], info["inst"]["hook"][0]
    title = (f"{EN[m['num']]} · I Ching Hexagram {m['num']} | Calm Vietnamese Instrumental | "
             f"{INST_EN[hook].split(' (')[0]} | NANVAU")
    if len(title) > 100:
        title = f"{EN[m['num']]} · I Ching Hexagram {m['num']} | Calm Instrumental | NANVAU"
    insts = [INST_EN[info["inst"][r][0]] for r in ("hook", "lead", "counter", "sparkle", "color", "pad")]
    chapters = "\n".join(f"{ts(max(0, a - 0.5))} {SEC_EN[n]}" for n, a, b in info["sections"])
    chapters = chapters.replace("0:00 Intro", "0:00 Intro", 1)
    change = (f"Moving lines {', '.join(str(i + 1) for i in info['moving'])} turn it into Hexagram "
              f"{c['num']} · {EN[c['num']]}, so the last chorus rises a step."
              if info["moving"] else "No moving lines: the hexagram stays still.")
    desc = f"""{EN[m['num']]} ({m['name']}) · {TRI_EN[m['upper']]} over {TRI_EN[m['lower']]}

This piece was not planned. Three coins were thrown six times ({cast_time}) and the hexagram that came out chose the mode, the tempo, the rhythm of the melody and every instrument you hear. {change}

Like ripe rice bowing its head, each phrase rises and then bows down. Like water, the music finds the low place.

Instruments: {', '.join(insts)}, with piano, guitar, bass, strings, harp, singing bell, hand percussion, birds and water.
Mode: {'Vietnamese Bắc (major pentatonic)' if 'Bắc' in info['mode'] else 'Vietnamese Ai (minor pentatonic)'} · {info['bpm']} BPM

Chapters
{chapters}

—
Bản nhạc này không soạn trước. Gieo ba đồng xu sáu lần, quẻ {m['name']} ({TRI_IMAGE[m['upper']]} trên, {TRI_IMAGE[m['lower']]} dưới) chọn điệu, nhịp, giai điệu và từng nhạc cụ. Như lúa chín cúi đầu, như nước ở chỗ thấp, mọi dòng tự chảy về.

Music for relaxing, reading, studying and quiet moments. © NANVAU · I Ching Music. Please do not re-upload.

#IChing #KinhDich #NANVAU #RelaxingMusic #VietnameseMusic #MeditationMusic #Hexagram{m['num']}"""
    tags = (f"I Ching music, Kinh Dịch, hexagram {m['num']}, {EN[m['num']]}, {m['name']}, NANVAU, "
            f"relaxing music, Vietnamese instrumental, {INST_EN[hook].split(' (')[0]}, "
            f"{INST_EN[lead].split(' (')[0]}, meditation music, study music, nhạc thư giãn")
    if info.get("style") == "co_phong":
        parts = [f"## {fn}", "", "Dán bản tiếng Anh làm tiêu đề, mô tả chính. Các thứ tiếng khác dán ở YouTube Studio →"
                 " video → Phụ đề/Bản dịch (Subtitles) → Thêm ngôn ngữ → Tiêu đề và mô tả.", ""]
        for lang, ti, de in titles_descs(m["num"], m["name"], EN[m["num"]], ", ".join(insts), chapters, cast_time):
            parts += [f"### {lang}", "", "Tiêu đề:", "```", ti[:100], "```", "Mô tả:", "```", de, "```", ""]
        parts += ["**Thẻ (tags):**", "```", tags + ", 易经, 周易, 易経, 주역, Yi King, I Ging, ancient music, temple music", "```", ""]
        return "\n".join(parts)
    return f"""## {fn}

**Tiêu đề (title):**
```
{title}
```

**Mô tả (description):**
```
{desc}
```

**Thẻ (tags):**
```
{tags}
```
"""


def main():
    no_video = "--khong-video" in sys.argv
    style = "hoa_tau" if "--hien-dai" in sys.argv else "co_phong"
    if "--tu" in sys.argv:
        return lam_lai(sys.argv[sys.argv.index("--tu") + 1], style, no_video)
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    now = datetime.datetime.now()
    out = args[0] if args else os.path.join(HERE, "lo_" + now.strftime("%Y-%m-%d_%H%M"))
    os.makedirs(out, exist_ok=True)

    lines, _ = cast()
    m, _, _ = read_cast(lines)
    n = TIEN_THIEN[m["upper"]]
    record = {"time": now.isoformat(timespec="minutes"), "count_lines": lines, "songs": [], "style": style}
    log = [f"# Lô nhạc NANVAU · I Ching Music · {now:%d/%m/%Y %H:%M}", "", "## Quẻ định số bài", "",
           f"**{m['name']}** (quẻ số {m['num']}, {EN[m['num']]}): {TRI_IMAGE[m['upper']]} trên, "
           f"{TRI_IMAGE[m['lower']]} dưới", "", "```", draw(lines), "```", "",
           f"Thượng quái **{m['upper']}** có số Tiên Thiên {n} → **{n} bài**", ""]
    yt = [f"# Tiêu đề và mô tả YouTube · lô {now:%d/%m/%Y}", ""]
    infos = []
    for s in range(1, n + 1):
        lines, _ = cast()
        seed = secrets.randbits(63)
        m0, _, _ = read_cast(lines)
        fn = f"{s:02d}_que_{m0['num']:02d}_{slug(m0['name'])}.mp3"
        info = H.make(lines, seed, os.path.join(out, fn), style)
        record["songs"].append({"lines": lines, "seed": seed, "file": fn})
        log += H.song_log(s, lines, info, fn)
        (thumbnail_co if style == "co_phong" else thumbnail)(info, os.path.join(out, fn.replace(".mp3", "_thumbnail.jpg")))
        yt.append(youtube_text(info, fn, f"{now:%d/%m/%Y}"))
        infos.append(info)
        print(f"Bài {s}/{n}: {m0['name']} → {fn}", flush=True)
        with open(os.path.join(out, "que.json"), "w") as f:
            json.dump(record, f, ensure_ascii=False, indent=1)
        with open(os.path.join(out, "que.md"), "w") as f:
            f.write("\n".join(log))
        with open(os.path.join(out, "youtube.md"), "w") as f:
            f.write("\n".join(yt))
    if not no_video:
        for i in range(n):
            V.S.clear()
            print("Video:", V.make_video(os.path.join(out, "que.json"), i), flush=True)
    print(out)


def lam_lai(qjson, style, no_video):
    """Làm lại nhạc, thumbnail, mô tả, video cho lô cũ, giữ nguyên quẻ đã gieo."""
    out = os.path.dirname(os.path.abspath(qjson))
    rec = json.load(open(qjson))
    rec["style"] = style
    json.dump(rec, open(qjson, "w"), ensure_ascii=False, indent=1)
    md = open(os.path.join(out, "que.md")).read()
    log = [md[:md.index("## Bài 1")].rstrip("\n"), ""]
    date = rec["time"][8:10] + "/" + rec["time"][5:7] + "/" + rec["time"][:4]
    yt = [f"# Tiêu đề và mô tả YouTube · lô {date}", ""]
    for s, song in enumerate(rec["songs"], 1):
        fn = song["file"]
        info = H.make(song["lines"], song["seed"], os.path.join(out, fn), style)
        log += H.song_log(s, song["lines"], info, fn)
        (thumbnail_co if style == "co_phong" else thumbnail)(info, os.path.join(out, fn.replace(".mp3", "_thumbnail.jpg")))
        yt.append(youtube_text(info, fn, date))
        print("Nhạc:", fn, flush=True)
    open(os.path.join(out, "que.md"), "w").write("\n".join(log))
    open(os.path.join(out, "youtube.md"), "w").write("\n".join(yt))
    if not no_video:
        for i in range(len(rec["songs"])):
            V.S.clear()
            print("Video:", V.make_video(qjson, i), flush=True)


if __name__ == "__main__":
    main()

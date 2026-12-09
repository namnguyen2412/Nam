#!/usr/bin/env python3
"""Tách hình anh Nam (ảnh thái cực quyền bên hồ) khỏi nền -> src/cutout.png."""
import cv2, numpy as np
from PIL import Image
im = Image.open('src/anh_nam_2.jpg').convert('RGB')           # 1080x1078
c = np.array(im)
img = cv2.cvtColor(c, cv2.COLOR_RGB2BGR)
H, W = img.shape[:2]
mask = np.full((H, W), cv2.GC_PR_BGD, np.uint8)
mask[40:, 80:990] = cv2.GC_PR_FGD
mask[:60, :] = cv2.GC_BGD
mask[:, :60] = cv2.GC_BGD
mask[:, 1010:] = cv2.GC_BGD
mask[:330, :330] = cv2.GC_BGD          # trời, cây bên trái đầu
mask[:220, 660:] = cv2.GC_BGD          # cây bên phải đầu
mask[330:450, 380:420] = cv2.GC_BGD     # mảng tối sau cổ
cv2.ellipse(mask, (495, 330), (110, 150), 0, 0, 360, cv2.GC_FGD, -1)     # mặt
cv2.ellipse(mask, (470, 820), (200, 230), 0, 0, 360, cv2.GC_FGD, -1)     # thân áo
cv2.ellipse(mask, (790, 470), (80, 150), -15, 0, 360, cv2.GC_FGD, -1)    # bàn tay giơ lên
bg = np.zeros((1, 65)); fg = np.zeros((1, 65))
cv2.grabCut(img, mask, None, bg, fg, 10, cv2.GC_INIT_WITH_MASK)
m = np.where((mask == 1) | (mask == 3), 255, 0).astype(np.uint8)
f = c.astype(np.int16)
green = (f[..., 1] > f[..., 0] + 4) & (f[..., 1] >= f[..., 2] - 2)     # lá cây: xanh lá trội hơn đỏ
lum = f.mean(axis=2)
olive = (f[..., 2] < f[..., 1] - 12) & (f[..., 0] - f[..., 1] < 22) & (lum < 150)
zone = np.zeros_like(olive); zone[250:560, 690:790] = True; zone[320:460, 370:440] = True   # kẽ ngón tay, sau cổ
notskin = (f[..., 0] - f[..., 1] < 30) & (lum < 175)
hand = np.zeros_like(olive); hand[260:470, 700:800] = True
m[green | (olive & zone) | (notskin & hand)] = 0
m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((7, 7), np.uint8))
n, lab, st, _ = cv2.connectedComponentsWithStats(m)
k = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA]); m = np.where(lab == k, 255, 0).astype(np.uint8)
m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((11, 11), np.uint8))
m = cv2.GaussianBlur(m, (5, 5), 0)
Image.fromarray(np.dstack([c, m])).save('src/cutout_2.png')

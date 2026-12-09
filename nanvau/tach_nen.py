#!/usr/bin/env python3
"""Tách hình anh Nam khỏi nền ảnh gốc (src/anh_nam.jpg) -> src/cutout.png (GrabCut, OpenCV)."""
import cv2, numpy as np
from PIL import Image
im = Image.open('src/anh_nam.jpg').convert('RGB')
box = (515, 345, 705, 535)
c = np.array(im.crop(box).resize((760, 760), Image.LANCZOS))
img = cv2.cvtColor(c, cv2.COLOR_RGB2BGR)
mask = np.full(img.shape[:2], cv2.GC_PR_BGD, np.uint8)
mask[20:760, 60:700] = cv2.GC_PR_FGD
mask[:330, :215] = cv2.GC_BGD; mask[:470, 452:] = cv2.GC_BGD; mask[:40, :] = cv2.GC_BGD
mask[:, 720:] = cv2.GC_BGD; mask[:, :30] = cv2.GC_BGD
cv2.ellipse(mask, (330, 200), (100, 115), 0, 0, 360, cv2.GC_FGD, -1)
cv2.ellipse(mask, (330, 570), (160, 150), 0, 0, 360, cv2.GC_FGD, -1)
bg = np.zeros((1, 65)); fg = np.zeros((1, 65))
cv2.grabCut(img, mask, None, bg, fg, 12, cv2.GC_INIT_WITH_MASK)
m = np.where((mask == 1) | (mask == 3), 255, 0).astype(np.uint8)
m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((9, 9), np.uint8))
n, lab, st, _ = cv2.connectedComponentsWithStats(m)
k = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA]); m = np.where(lab == k, 255, 0).astype(np.uint8)
m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8))
m = cv2.GaussianBlur(m, (11, 11), 0)
Image.fromarray(np.dstack([c, m])).save('src/cutout.png')

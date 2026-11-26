# MV "Biển Ru": làm bằng Gemini (Veo), one-shot, không khớp miệng

- **Công cụ:** app/web Gemini → chọn **Video (Veo)**
- **Độ dài mỗi clip:** Gemini tạo clip **8 giây**, nên chia **14 clip × 8s = 1:52**, vừa khít bản gốc
- **Tỉ lệ:** 9:16 (nếu Gemini cho chọn; nếu không thì để mặc định rồi crop trong CapCut)
- **Không khớp miệng:** cô gái không hát, chỉ biểu cảm. Nhạc gốc ghép sau.
- **Kiểu quay:** one-shot liền mạch, chuyển cảnh bằng biến hình vật thể

## Cách nối các clip cho liền

1. **Clip 1:** đính kèm **ảnh 2** (cô gái chống cằm, mặt rõ nhất) làm ảnh tham chiếu nhân vật, rồi dán prompt Clip 1.
2. **Từ clip 2 trở đi:** mở clip vừa tạo, **dừng ở khung hình cuối cùng → chụp màn hình**. Đính kèm ảnh đó vào prompt clip tiếp theo. Ảnh này vừa làm khung đầu, vừa giữ mặt cô gái.
3. Nếu mặt bị lệch dần sau vài clip, đính kèm thêm ảnh 2 (nếu Gemini cho nhiều ảnh), hoặc tạo lại clip đó.
4. Làm **tuần tự** từng clip. Clip nào xấu thì tạo lại ngay, đừng đi tiếp.
5. **Ghép trong CapCut:**
   - Xếp 14 clip theo thứ tự và cắt 1–2 frame trùng ở mỗi chỗ nối.
   - Tắt tiếng clip AI rồi chèn nhạc "Biển Ru" bản gốc 1:52.
   - Chỗ nào còn khựng thì bật *Optical flow*. Không dùng hiệu ứng mờ đen.

Mọi prompt đã kèm sẵn mô tả nhân vật và câu "one-shot", chỉ cần copy nguyên khối.

---

### Clip 1 (0:00 – 0:08): Cánh sen → biển xanh
```
Use the girl in the attached image as the main character (same face, long wavy platinum-blonde hair, violet-blue eyes, white lotus and pearl hair ornaments, aqua teardrop earrings, turquoise bead necklace). She wears a flowing sheer white-and-pale-pink áo dài style dress with gold lotus embroidery, a light veil and a straw sun hat.
Extreme macro of one pink lotus petal floating on sparkling turquoise water. The camera smoothly pulls back and rises, revealing a calm blue sea, bright blue sky, fluffy white clouds, warm golden sunlight, and a small wooden boat decorated with lotus flowers where the girl sits reading an old book.
One continuous camera move, no cuts, dreamy ethereal fantasy style, no text, no music, soft ocean ambience only.
```

### Clip 2 (0:08 – 0:16): Đọc sách, bướm bay
```
Continue seamlessly from the attached image (first frame), same girl, same outfit.
The camera slowly orbits around the girl reading on the wooden boat; wind lifts her hair and veil, white butterflies flutter around her, golden sunlight on the sea. She turns a page and smiles softly. The camera ends pushing over her shoulder into the open page, framing an ink drawing of a butterfly.
One continuous camera move, no cuts, dreamy ethereal style, no text, no music.
```

### Clip 3 (0:16 – 0:24): Bướm vẽ hóa bướm thật
```
Continue seamlessly from the attached image (first frame), same girl, same outfit.
The ink butterfly drawing on the book page glows and slowly morphs into a real glowing white butterfly that peels off the paper and flies up. The camera follows it up to the girl's face; her eyes widen with delight, she smiles and the butterfly lands on her fingertip.
One continuous camera move, smooth morph transition, no cuts, no text, no music.
```

### Clip 4 (0:24 – 0:32): Buồn ngủ
```
Continue seamlessly from the attached image (first frame), same girl, same outfit.
The butterfly flutters away into the sunlight and she watches it go. Her eyelids grow heavy, she yawns softly behind her hand, the boat rocks gently on small waves. The camera slowly pushes into an extreme close-up of her eyes gently closing, long lashes, warm golden light.
One continuous camera move, no cuts, no text, no music.
```

### Clip 5 (0:32 – 0:40): Úp sách lên mặt
```
Continue seamlessly from the attached image (first frame), same girl, same outfit.
The camera pulls back from her closed eyes as she lies down on lotus cushions in the boat and places the open book over her face, hands resting on her chest, straw hat beside her. The camera rises slowly above the boat floating on the sparkling blue sea under white clouds.
One continuous camera move, no cuts, peaceful, no text, no music.
```

### Clip 6 (0:40 – 0:48): Trang sách hóa sóng, nước phát sáng
```
Continue seamlessly from the attached image (first frame), top view of the boat on the sea.
The pages of the book on her face flutter in the wind; their ink lines flow out of the paper and morph into real rippling waves spreading across the sea. The water starts glowing soft magical blue and the reflected clouds swirl. The camera tilts down and dives toward the glowing water surface.
One continuous camera move, smooth morph transition, no cuts, no text, no music.
```

### Clip 7 (0:48 – 0:56): Xuyên mặt nước vào giấc mơ
```
Continue seamlessly from the attached image (first frame).
The camera passes through the glowing water surface, which turns into a mirror, into a magical dream sea under a pastel pink and lavender sky with luminous white clouds. A swirl of lotus petals spins together and morphs into the girl (same face, same outfit, barefoot) standing on the calm water, looking around in wonder, eyes wide and sparkling.
One continuous camera move, smooth morph transition, no cuts, no text, no music.
```

### Clip 8 (0:56 – 1:04): Đi trên mặt biển, sen nở dưới chân
```
Continue seamlessly from the attached image (first frame), same girl, same outfit.
She walks slowly on the water in wonder; every step blooms a glowing pink lotus. Her veil floats weightlessly, glowing butterflies follow her. The camera tracks down to her feet as a giant lotus opens beneath her and she sinks gently through its glowing center, the camera following her down.
One continuous camera move, no cuts, dreamy, no text, no music.
```

### Clip 9 (1:04 – 1:12): Thế giới dưới nước phát sáng
```
Continue seamlessly from the attached image (first frame), same girl, same outfit.
She floats down into a luminous underwater dream world with light rays from above. Rising bubbles morph into tiny silver fish made of light; the trailing edges of her veil transform into glowing jellyfish drifting beside her. Her hair floats beautifully; she smiles in quiet amazement.
One continuous camera move, smooth morph transitions, no cuts, no text, no music.
```

### Clip 10 (1:12 – 1:20): Chạm tay vào bức tường nước
```
Continue seamlessly from the attached image (first frame), same girl, same outfit, underwater dream world.
She reaches a shimmering swirling wall of blue water light and presses her palm against it; a faint glowing hand meets hers from the other side. Her eyes fill with gentle tears, a hopeful emotional smile. The wall softly shatters into thousands of glowing bubbles rushing upward, and the camera rises with them.
One continuous camera move, no cuts, no text, no music.
```

### Clip 11 (1:20 – 1:28): Bọt nước hóa hoa và bướm
```
Continue seamlessly from the attached image (first frame).
The glowing bubbles break the sea surface and morph into pink lotus petals and white butterflies spiraling into a golden sunset sky with sunlit clouds. The girl (same face, same outfit) rises from the sea in the center of the spiral and lands lightly on the waves, laughing brightly.
One continuous camera move, smooth morph transition, no cuts, no text, no music.
```

### Clip 12 (1:28 – 1:36): Múa trên sóng
```
Continue seamlessly from the attached image (first frame), same girl, same outfit.
She dances joyfully on gentle waves at golden sunset, spinning and laughing, her sheer dress and veil swirling like ribbons, petals and butterflies around her, dolphins leaping far away. The camera orbits her; at the end she spins close to the lens and her swirling dress fills the whole frame, its colors flowing from gold into deep night blue.
One continuous camera move, no cuts, no text, no music.
```

### Clip 13 (1:36 – 1:44): Đêm trăng, bướm trên ngón tay
```
Continue seamlessly from the attached image (first frame).
The swirling night-blue fabric unfolds and morphs into a starry night sky over a calm glowing sea full of floating lotus flowers; the setting sun transforms into a huge full moon. The camera drifts down to the girl (same face, same outfit) kneeling on a large lotus leaf; a glowing butterfly lands on her finger, she gazes at it tenderly, then it dissolves into sparkles that grow until soft white light fills the frame.
One continuous camera move, smooth morph transitions, no cuts, no text, no music.
```

### Clip 14 (1:44 – 1:52): Tỉnh dậy trên thuyền
```
Continue seamlessly from the attached image (first frame).
The soft white light morphs into warm sunlight shining through the pages of the book on the girl's face (same face, same outfit). Back on the wooden boat on the blue sea under white clouds, she lifts the book, blinks sleepily, finds a glowing pink lotus petal on the open page and smiles happily, hugging the book to her chest. The camera rises into a wide aerial shot of the lone boat, a single lotus petal floating beside it.
One continuous camera move, no cuts, no text, no music.
```

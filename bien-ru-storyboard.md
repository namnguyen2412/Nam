# MV "Biển Ru": one-shot, biến đổi mượt (prompt cho Flow Omni)

- **Kiểu quay:** ONE-SHOT, một cú máy liền mạch suốt 1:52, không cắt cảnh. Cảnh nọ chuyển sang cảnh kia bằng cách **biến hình vật thể** (cánh sen → bướm, trang sách → sóng, bọt nước → cá phát sáng, mặt trời → mặt trăng…)
- **Thời lượng:** 8 đoạn × 15s, đoạn 8 cắt còn 7s → **1:52**
- **Tỉ lệ:** 9:16 (giống ảnh gốc)
- **Ảnh tham chiếu (Ingredients):** đưa cả 6 ảnh của cô gái vào để giữ mặt, tóc và trang sức
- **Nối đoạn (quan trọng nhất):** đoạn sau **luôn bắt đầu bằng khung hình cuối của đoạn trước** (Extend / Frames to Video). Mỗi đoạn kết thúc đúng ở vật thể mà đoạn sau sẽ biến đổi, nên khi ghép sẽ không thấy chỗ nối.
- **Khớp miệng:** nếu Flow Omni có ô audio / lip-sync thì bật cho các đoạn `[HÁT]`. Nếu không có, cứ dùng prompt như dưới (cô gái ngậm miệng hoặc ngân nhẹ) rồi ghép nhạc gốc.
- **Âm thanh:** để *no music* cho nhạc gốc không bị lẫn.

---

## Câu mô tả nhân vật (dán vào ĐẦU mọi prompt)

```
Same girl as reference images: long wavy platinum-blonde hair, soft violet-blue eyes, rosy cheeks,
white lotus hair ornaments with gold filigree and hanging pearl strands, aqua teardrop earrings,
turquoise bead necklace with a small lotus pendant. Outfit for the sea: a flowing sheer white-and-pale-pink
áo dài style dress with gold lotus embroidery, a light translucent veil, a woven straw sun hat.
Dreamy ethereal fantasy style, soft glow, highly detailed, cinematic, consistent face.
```

## Câu kết thúc (dán vào CUỐI mọi prompt)

```
ONE CONTINUOUS SHOT, single unbroken camera move, no cuts, no scene change, no fade to black.
All transitions are seamless morphing transformations of objects. Smooth fluid motion, 15 seconds,
no text, no subtitles, no music, ambient sound only, lips closed or softly humming, no talking.
```

---

## ĐOẠN 1 (0:00 – 0:15): Cánh sen → biển → cô gái đọc sách
**Mở bằng:** cận macro một cánh sen trên mặt nước · **Kết bằng:** máy đẩy sát vào hình bướm vẽ trên trang sách
**Cảm xúc:** bình yên, mỉm cười nhẹ

```
Opens on an extreme macro of a single pink lotus petal floating on sparkling turquoise water.
The camera continuously pulls back and rises, revealing a calm sea, bright blue sky, big fluffy white clouds
and warm golden sunlight. The petal drifts against a small wooden boat decorated with lotus flowers,
where the girl sits reading an old book. The camera glides around her in one smooth arc, wind lifting her
hair and veil, white butterflies fluttering. She turns a page and smiles softly. The camera ends pushing
slowly over her shoulder into the open page, framing a delicate ink drawing of a butterfly.
```

## ĐOẠN 2 (0:15 – 0:30): Bướm vẽ hóa bướm thật → buồn ngủ
**Mở bằng:** hình bướm vẽ trên trang sách · **Kết bằng:** cận đôi mắt cô gái từ từ khép lại
**Cảm xúc:** ngạc nhiên → thích thú → lim dim

```
Starts on the ink butterfly drawing on the book page. The drawing glows and seamlessly morphs into a real
glowing white butterfly that peels off the paper and flies up. The camera follows it in one continuous move
up to the girl's face: her eyes widen in delight, she smiles and lets it land on her fingertip.
The butterfly flutters away into the sunlight; she watches it, then her eyelids grow heavy and she yawns softly.
The camera slowly pushes into an extreme close-up of her eyes gently closing, long lashes, golden light.
```
`[HÁT]` nếu có khớp miệng: thay câu "she yawns softly" bằng *"she sings softly to the butterfly"*.

## ĐOẠN 3 (0:30 – 0:45): Úp sách lên mặt → trang sách hóa sóng
**Mở bằng:** cận mắt đang nhắm · **Kết bằng:** máy lao xuống mặt nước đang phát sáng
**Cảm xúc:** thư thái, chìm vào giấc ngủ

```
Starts on an extreme close-up of her closed eyes. The camera pulls back as she lies down on lotus cushions
in the gently rocking boat and places the open book over her face, hands resting on her chest.
The camera rises above the boat in one unbroken move. The book's pages flutter in the wind and their
ink lines flow out and morph into real rippling waves spreading across the sea. The water begins to glow
soft blue and the reflected clouds swirl. The camera tilts down and dives straight toward the glowing surface.
```

## ĐOẠN 4 (0:45 – 1:00): Xuyên qua mặt nước vào thế giới mơ
**Mở bằng:** mặt nước phát sáng sát máy · **Kết bằng:** bông sen dưới chân nở to, nuốt khung hình
**Cảm xúc:** ngỡ ngàng, mắt mở to

```
Starts at the glowing water surface. The camera passes through it seamlessly, the surface turns into a mirror,
and the world flips into a magical dream sea under a pastel pink and lavender sky with luminous white clouds.
A swirl of lotus petals spins together and morphs into the girl standing barefoot on the calm water.
She walks forward in wonder, lips parted, eyes sparkling; every step blooms a glowing pink lotus.
Her veil floats weightlessly, glowing butterflies follow. The camera tracks down to her feet as a giant lotus
opens beneath her and she sinks gently through its glowing center, the camera following her down.
```

## ĐOẠN 5 (1:00 – 1:15): Đáy biển phát sáng, chạm tay vào bức tường nước
**Mở bằng:** chìm qua lõi bông sen · **Kết bằng:** bức tường nước vỡ thành vô số bọt sáng bay lên
**Cảm xúc:** xúc động, rưng rưng (giống ảnh 1)

```
Continues sinking through the lotus center into a luminous underwater dream world, light rays from above.
Rising bubbles morph into tiny silver fish made of light; the trailing edges of her veil transform into
glowing jellyfish that drift beside her. Her hair floats beautifully. She reaches a shimmering swirling wall
of blue water light and presses her palm against it; a faint glowing hand meets hers from the other side.
Her eyes fill with gentle tears, a hopeful emotional smile. The wall shatters softly into thousands of
glowing bubbles that rush upward, and the camera rises with them.
```
`[HÁT]` đoạn hợp để hát cao trào.

## ĐOẠN 6 (1:15 – 1:30): Bọt nước hóa hoa và bướm, múa trên sóng
**Mở bằng:** bọt sáng bay lên · **Kết bằng:** tà váy xoay kín khung hình, màu chuyển xanh đêm
**Cảm xúc:** cười rạng rỡ, tự do (giống ảnh 3)

```
Starts with glowing bubbles rushing upward; as they break the surface they morph into pink lotus petals
and white butterflies spiraling into a golden sunset sky with sunlit clouds. The girl rises from the sea
in the center of the spiral and dances joyfully on the gentle waves, spinning and laughing brightly,
her sheer dress and veil swirling like ribbons, dolphins leaping far away, sparkling sea spray.
One continuous orbiting camera move. At the end she spins close to the lens and her swirling dress
fills the whole frame, its colors flowing from gold into deep night blue.
```

## ĐOẠN 7 (1:30 – 1:45): Tà váy hóa bầu trời đêm, mặt trời hóa mặt trăng
**Mở bằng:** tà váy xanh đêm kín khung · **Kết bằng:** bướm tan thành ánh sáng trắng phủ kín khung hình
**Cảm xúc:** dịu dàng, tiếc nuối (giống ảnh 4)

```
Starts with swirling night-blue fabric filling the frame; it unfolds and morphs into a starry night sky
over a calm glowing sea full of floating lotus flowers, and the setting sun transforms into a huge full moon.
The camera drifts down in one move to the girl kneeling on a large lotus leaf on the water. She reaches out
one finger and a glowing butterfly lands on it; she gazes at it with tender, slightly wistful eyes and softly
closes her eyes. The butterfly dissolves into sparkles that grow brighter and brighter until soft white light
fills the entire frame.
```

## ĐOẠN 8 (1:45 – 1:52, tạo 15s rồi cắt còn 7s): Ánh sáng trắng hóa nắng qua trang sách, tỉnh dậy
**Mở bằng:** ánh sáng trắng · **Kết bằng:** cảnh rộng từ trên cao, lặp lại cảnh mở đầu
**Cảm xúc:** ngơ ngác → hạnh phúc

```
Starts in soft white light that morphs into warm sunlight shining through the pages of the book on her face.
Back in reality, blue sea, white clouds, golden afternoon sun. She lifts the book from her face and blinks
sleepily, then notices a glowing pink lotus petal and a tiny seashell resting on the open page.
She smiles happily and hugs the book to her chest. A white butterfly flies off toward the horizon while the
camera rises and pulls back in one smooth move into a wide aerial shot of the lone boat on the sparkling sea,
a single lotus petal floating beside it, mirroring the opening shot.
```

---

## Mẹo cho one-shot mượt

1. **Làm tuần tự, không làm song song.** Tạo xong đoạn 1, chọn bản đẹp nhất rồi mới Extend sang đoạn 2. Nếu một đoạn hỏng thì chỉ làm lại từ đoạn đó trở đi.
2. **Khung đầu phải trùng khung cuối.** Nếu Flow tự đổi góc máy ở đầu đoạn mới, thêm *"continue exactly from the first frame, same camera position"*.
3. **Nếu biến hình bị giật:** thêm *"slow gradual morph over 2 seconds"*, hoặc giảm số vật thể biến đổi trong đoạn đó.
4. **Chỗ nối khi ghép CapCut:** cắt bỏ khung trùng giữa hai đoạn (thường 1–2 frame). Nếu vẫn thấy khựng thì thêm *Smooth / Optical flow* 4–6 frame, **không dùng** chuyển cảnh mờ đen hay trắng.
5. **Ghép nhạc gốc 1:52** và căn cho cao trào rơi vào đoạn 5–6.
6. Gửi lời bài hát kèm mốc thời gian, mình sẽ chỉnh từng phép biến hình cho trúng lời.

# Bàn giao: MV "Biển Ru"

## Yêu cầu của anh Nam (nguyên văn theo thứ tự)
1. "Làm vid biển ru dựa trên ảnh này thêm các biểu cảm khác của cô gái phù hợp bản nhạc, làm bản 1:52 gốc ban đầu nha, dùng flow omni làm, vid 15s một nối khớp, khớp miệng hát luôn nếu dc, còn ko bỏ khớp miệng, biển xanh, mây trắng nắng vàng, có thể đổi trang phục cho phù hợp, có hoa lá bướm thêm vào, cô gái đang đọc sách trên thuyền... sau buồn ngủ úp sách lên mặt, mơ một giấc mơ kì lạ về biển theo lời bài hát ..."
2. "Vẫn oneshot nha. Biến đổi đối tg mượt mà"
3. "Vầy dùng gemini đi, ko cần khớp miệng nha cho dễ, nối đủ các cảnh thôi, bài biển ru ấy...."
4. (gửi `assets/13 - Bien Ru - ban 1.mp3`) "Bản này nè, làm cho thật đẹp mơ màng, one shot,"
5. "Cho gemini làm vid đi bạn hóng quá" → phiên đám mây không vào được Gemini; đã đưa 2 cách: dùng API key Veo, hoặc anh tự tạo clip rồi phiên này ghép.
6. "Thế để muse làm vậy" → chưa rõ Muse là công cụ gì, không tìm thấy connector hay agent nào tên Muse.
7. "Tg phiên này kết nối máy tính" / "Bạn làm đi" → chưa máy nào chia sẻ thư mục cho phiên đám mây, nên đã làm bản xem trước dựng từ ảnh.
8. "Đẩy hết lên một nhánh rồi báo tên nhánh"

## Tệp
- `assets/anh1.png` … `anh6.png`: ảnh nhân vật
  - anh1: chạm tay vào bức tường nước
  - anh2: chống cằm, mặt rõ nhất
  - anh3: múa giữa hồ sen
  - anh4: đêm trăng, bướm trên ngón tay
  - anh5: ôm sách
  - anh6: nắng vàng, có bướm
- `assets/13 - Bien Ru - ban 1.mp3`: nhạc dài 1:53. Lời có sẵn trong tag lyrics (`ffprobe -show_entries format_tags`).
- `storyboard.md`: 14 prompt Gemini Veo (8s/clip), one-shot, gắn lời và mốc thời gian.
- `previews/bien_ru_preview.mp4`: bản xem trước dựng từ 6 ảnh (Ken Burns, chuyển cảnh mờ, glow) với nhạc gốc. Không phải video AI.
- `previews/build_preview.py`: script ffmpeg dựng bản xem trước (`python3 previews/build_preview.py`).
- `previews/bien_ru_preview_iphone11.mp4`: bản dọc 9:16 (1080x1920) cho iPhone 11, H.264 High 4.1, ~38 MB. Dựng lại: `python3 previews/build_preview.py --phone`.

## Mốc đoạn nhạc
Ước theo độ to nhỏ của bản nhạc, chưa nhận dạng giọng hát:

| Đoạn | Thời gian |
|---|---|
| Intro | 0–16 |
| Verse | 16–29 |
| Rise | 29–42 |
| Bloom 1 | 43–57 |
| Drift | 58–63 |
| Light | 64–78 |
| Nghỉ | 79–83 |
| Bloom lớn + Outro | 84–113 |

## Việc còn lại
1. Tạo 14 clip thật theo `storyboard.md`. Mỗi clip lấy khung cuối của clip trước làm ảnh đầu vào. Cần Gemini/Veo trên máy anh, hoặc API key có quyền Veo (tốn phí, ước 15–45 USD).
2. Hỏi anh Nam "Muse" là công cụ gì.
3. Ghép 14 clip với nhạc gốc: cắt 1–2 frame trùng ở mỗi chỗ nối, clip 14 chỉnh 0.9x, thêm glow và grain nhẹ, xuất MP4 1:53.
4. Có thể chạy whisper trên máy để lấy timestamp lời chính xác rồi chỉnh mốc.

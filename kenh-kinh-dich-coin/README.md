# Series: "Trade coin bằng huyền học" (thử nghiệm có số liệu thật)

Ý tưởng: lấy các phương pháp bói toán (Kinh Dịch, ngũ hành, tử vi, chiêm tinh, thần số học)
đem đi trade coin trên **dữ liệu thật của Binance**, rồi công bố kết quả đúng như nó ra.
Phần "đào sâu tại sao" dùng tâm lý học để giải thích vì sao người ta vẫn tin.

Nguyên tắc của kênh:
- **Số liệu thật, không chỉnh cho đẹp.** Ra lỗ thì nói lỗ.
- Luôn so với **tung đồng xu** (ngẫu nhiên). Đây là "đối thủ" chuẩn của mọi phương pháp.
- Video nào cũng có dòng: *"Thử nghiệm cho vui, không phải lời khuyên đầu tư."*

## Lộ trình các tập

| Tập | Chủ đề | Kết quả chính | Trạng thái |
|---|---|---|---|
| 1 | Gieo quẻ Kinh Dịch trade futures 1 năm | 1000$ lên 6.805$ rồi về 95$. 2.000 lần gieo: trung vị còn 6$ | **Có số liệu + biểu đồ** |
| 2 | Chọn ngày vào lệnh theo ngũ hành "ngày sinh" của coin | Ngày "tốt" còn thua bộ lọc ngẫu nhiên (thua 97% số lần năm 2025) | Có số liệu |
| 3 | Thầy bói + phân tích kỹ thuật kết hợp | Thêm ngũ hành không giúp gì; đòn bẩy 3x cháy mọi phương án | Có số liệu |
| 4 | Cho AI học chart 300 coin | Thắng ngẫu nhiên rõ, nhưng phí ăn gần hết lợi nhuận | Có số liệu |
| 5 | Vì sao quẻ từng lãi gấp 6.8 lần? (tâm lý học) | Thiên kiến kẻ sống sót, "chỉ người thắng mới khoe" | Viết kịch bản |
| 6 | Trade theo sao Thủy nghịch hành | — | Cần chạy backtest |
| 7 | Thần số học: "số chủ đạo" của coin theo ngày ra mắt | — | Cần chạy backtest |
| 8 | Trăng tròn / trăng non và giá BTC | — | Cần chạy backtest |

---

## Kịch bản tập 1 (video dọc 60–90 giây)

**Tiêu đề gợi ý:**
- "Tôi giao 1000$ cho Kinh Dịch trade coin suốt 1 năm"
- "Gieo quẻ trade coin: x6.8 tài khoản… rồi chuyện gì xảy ra?"

**[0–3s] Mở đầu**
> "Tôi đưa 1000 đô cho Kinh Dịch quyết định: mua hay bán coin. Suốt một năm. Đây là kết quả."

**[3–15s] Luật chơi**
> "Mỗi ngày tôi lấy 5 đồng coin tăng mạnh nhất hôm trước. Gieo quẻ bằng 3 đồng xu, 6 lần, đúng như cổ thư.
> Quẻ nhiều hào dương thì mua, nhiều hào âm thì bán, còn lại đứng ngoài.
> Futures, đòn bẩy 3 lần, dữ liệu thật của Binance năm 2025."

**[15–35s] Cao trào** (hiện biểu đồ, đường xanh đi lên)
> "Tháng 1, tháng 2… quẻ bắt đầu thắng. Tháng 3 tài khoản gấp 3.
> Ngày 21 tháng 4: **6.805 đô**. Gấp gần 7 lần. Lúc này tôi bắt đầu tin thật."

**[35–55s] Cú ngoặt** (đường xanh rơi)
> "Rồi quẻ đổi chiều. Ba tháng sau tài khoản về dưới vốn.
> Cuối năm: **95 đô**.
> Để so sánh: tung đồng xu còn 533 đô. Mua BTC rồi để đó còn 937 đô."

**[55–75s] Sự thật**
> "Có thể quẻ của tôi xui? Nên tôi cho máy gieo lại **2.000 lần**.
> Kết quả: một nửa số lần còn chưa tới 6 đô. 23% cháy sạch tài khoản. Chỉ 4% có lãi.
> Quẻ đoán đúng 49,5%. Tức là… y như tung đồng xu."

**[75–90s] Kết + mồi tập sau**
> "Vậy sao vẫn có người khoe gieo quẻ trade lãi to? Vì trong 2.000 người, sẽ có vài chục người thắng như tôi hồi tháng 4. Và chỉ họ mới lên tiếng.
> Tập sau: tôi thử chọn ngày vào lệnh theo **ngũ hành ngày sinh của từng đồng coin**. Follow để xem."

**Dòng chữ cố định cuối video:**
> *Thử nghiệm cho vui trên dữ liệu quá khứ. Không phải lời khuyên đầu tư. Futures có đòn bẩy có thể làm mất toàn bộ vốn.*

**Hình ảnh gợi ý:**
- Cận cảnh tay gieo 3 đồng xu, hiện quẻ (ví dụ ䷔ Phệ Hạp).
- Biểu đồ `charts/ep1_duong_von.png`: lần lượt hiện từng đường, dừng ở đỉnh 21/4, rồi cho rơi.
- Con số lớn trên màn hình: 1000$ → 6.805$ → 95$.

---

## File trong thư mục

- `charts/ep1_duong_von.png`: biểu đồ đường vốn tập 1 (nền tối, dùng được cho video).
- `charts/ep1_duong_von.html`: bản gốc của biểu đồ, sửa chữ hoặc màu rồi xuất lại được.
- `charts/ep1_data.json`: số liệu đường vốn từng ngày.

# Phiếu tạm tính — so sánh bố cục & prompt chỉnh sửa

Mục tiêu: bill **bên trái** phải có bố cục, kiểu chữ thông tin, và phân cấp **nét thanh / nét đậm** giống bill **bên phải**.

---

## 1. So sánh bố cục 2 bill

| Vùng | Trái (cần sửa) | Phải (chuẩn cần giống) |
|------|----------------|------------------------|
| **Header** | Tên quán + địa chỉ nằm **trên** tiêu đề | Tiêu đề `PHIẾU TẠM TÍNH` nằm **đầu tiên**, chữ lớn, **đậm**, căn giữa |
| **Metadata** | Mã HĐ, TN, Bàn, Ngày, Giờ vào/ra — khoảng cách chữ hơi lệch | Cùng các dòng, **căn trái**, font **thanh** (thin), đều, dễ đọc |
| **Bảng món** | 5 cột STT / Tên món / SL / Đơn giá / Thành tiền — hơi chật | Header cột **đậm**; tên món & số liệu font **thanh**, mono/đều nét; khoảng cột rộng hơn |
| **Tổng tiền** | Các dòng thành tiền / VAT / tổng xếp bình thường, ít phân cấp | Các dòng phụ **căn phải**, nét thanh; `TỔNG TIỀN` + số tiền **to và rất đậm** |
| **QR + ngân hàng** | QR **giữa**; chữ “Quét QR…” **trên** QR; thông tin NH **dưới** QR (xếp dọc) | QR **bên phải**; khối text NH (**Techcombank**, tên Cty, STK) **bên trái QR** (cạnh nhau) |
| **Footer** | Tên Cty / địa chỉ không nổi như khối cuối | Khối tên Cty + địa chỉ ở **cuối**, font **đậm, condensed**, rõ như block riêng |
| **Nét chữ** | Phân cấp thanh/đậm yếu, dễ “đều đều” | Đậm: tiêu đề, header cột, TỔNG TIỀN, footer Cty. Thanh: metadata, dòng món, giá, dòng phụ tổng |

### Tóm tắt lệch cần sửa trên trái

1. Đưa tên quán / địa chỉ **xuống footer**, không để trên tiêu đề.  
2. Tiêu đề luôn **trên cùng**, lớn + đậm.  
3. Metadata + body: **nét thanh**; header bảng + tổng + footer: **nét đậm**.  
4. Đổi khu QR từ stack dọc giữa → **text NH trái + QR phải**.  
5. `TỔNG TIỀN` phải nổi rõ hơn mọi dòng khác (size + weight).

---

## 2. Prompt gốc (kiểu sinh ra bill trái — tránh dùng)

```text
Tạo ảnh hóa đơn giấy nhiệt nhà hàng Việt Nam "PHIẾU TẠM TÍNH".
Phía trên in tên quán và địa chỉ, rồi tiêu đề.
Bảng món 5 cột. Phía dưới in tổng tiền.
Giữa phiếu có chữ "Quét QR để thanh toán", QR code ở giữa, dưới QR in tên ngân hàng và số tài khoản.
Font đều, dễ đọc trên giấy nhiệt.
```

---

## 3. Prompt đã chỉnh (bắt buộc giống bill phải)

Dùng nguyên khối dưới đây khi generate / render phiếu tạm tính:

```text
Tạo ảnh phiếu tạm tính nhà hàng Việt Nam in trên giấy nhiệt (thermal receipt), đen trắng, khổ hẹp dọc, nền giấy vàng nhạt hơi nhăn. Bố cục và phân cấp chữ PHẢI giống mẫu bill chuẩn bên phải — không dùng bố cục bill trái.

=== BỐ CỤC TỪ TRÊN XUỐNG (bắt buộc đúng thứ tự) ===

1) HEADER — chỉ tiêu đề trước:
   - Dòng đầu tiên, căn giữa: "PHIẾU TẠM TÍNH"
   - Font sans-serif lớn, nét RẤT ĐẬM (bold), chữ hoa đầy đủ
   - KHÔNG in tên quán / địa chỉ / logo phía trên tiêu đề

2) METADATA — ngay dưới tiêu đề, căn TRÁI, nét THANH (thin/light):
   - Mã HĐ: ...
   - TN: ...
   - Bàn: ...
   - Ngày: ...
   - Giờ vào: ...
   - Giờ ra: ...
   - Font đều, khoảng dòng thoáng, không đậm, không căn giữa

3) BẢNG MÓN — 5 cột: STT | Tên món | SL | Đơn giá | Thành tiền
   - Dòng header cột: nét ĐẬM, rõ
   - Từng dòng món + số lượng + giá: font mono hoặc sans đều nét, nét THANH, dễ đọc
   - Khoảng cách cột rộng, không chật; số căn phải trong cột tiền
   - Có đường kẻ ngang mỏng kiểu giấy nhiệt phân tách header / body / tổng

4) KHỐI TỔNG — căn PHẢI, phân cấp rõ:
   - Các dòng phụ (Thành tiền, Tiền thuế VAT 8%, …): nét THANH, size thường
   - Dòng "TỔNG TIỀN" + số tiền (vd: 1,254,200 đ): size LỚN HƠN hẳn, nét RẤT ĐẬM
   - "TỔNG TIỀN" phải là điểm nhấn typography mạnh nhất sau tiêu đề

5) KHỐI THANH TOÁN QR — bố cục NGANG (không xếp dọc giữa):
   - Bên TRÁI QR: khối text căn trái
        Techcombank
        CONG TY TNHH COM NIEU THO NGHIEP
        999935888
     (nét thanh đến vừa, không in đậm bằng TỔNG TIỀN)
   - Bên PHẢI: mã QR vuông rõ nét
   - KHÔNG đặt chữ "Quét QR để thanh toán" phía trên QR
   - KHÔNG để QR căn giữa rồi bank info phía dưới QR

6) FOOTER — cuối phiếu:
   - Tên công ty + địa chỉ in thành khối riêng
   - Font condensed, nét ĐẬM, căn giữa hoặc full-width block
   - Đây mới là chỗ đặt thông tin thương hiệu / địa chỉ (không đặt ở đầu phiếu)

=== KIỂU CHỮ / NÉT THANH–ĐẬM (bắt buộc) ===

NÉT ĐẬM (bold):
- "PHIẾU TẠM TÍNH"
- Header cột bảng (STT, Tên món, SL, Đơn giá, Thành tiền)
- "TỔNG TIỀN" và số tổng
- Khối tên công ty + địa chỉ ở footer

NÉT THANH (thin):
- Mọi dòng metadata (Mã HĐ, TN, Bàn, Ngày, Giờ vào, Giờ ra)
- Tên món, số lượng, đơn giá, thành tiền từng dòng
- Các dòng tổng phụ (Thành tiền, VAT, …)
- Text ngân hàng bên trái QR

=== RÀNG BUỘC CHẤT LƯỢNG ===
- Giống giấy nhiệt thật: contrast cao, chữ sắc, hơi grain nhẹ
- Không card, không màu, không icon màu, không watermark
- Không thêm badge/sticker đè lên nội dung
- Giữ đúng thứ tự vùng: Tiêu đề → Metadata → Bảng → Tổng → (Bank trái + QR phải) → Footer Cty
- Nếu xung đột với thói quen “tên quán trên đầu”, ưu tiên footer như mẫu phải
```

---

## 4. Checklist nhanh trước khi render

- [ ] Tiêu đề là dòng đầu, đậm, lớn  
- [ ] Không có tên quán phía trên tiêu đề  
- [ ] Metadata căn trái, nét thanh  
- [ ] Header bảng đậm; dòng món thanh, cột thoáng  
- [ ] `TỔNG TIỀN` to + đậm, các dòng phụ thanh, căn phải  
- [ ] Bank text **trái** — QR **phải** (không stack dọc giữa)  
- [ ] Tên Cty + địa chỉ ở **cuối**, đậm  

---

## 5. Biến nội dung (điền khi in thật)

Thay các placeholder trong prompt / template:

| Placeholder | Ví dụ |
|-------------|--------|
| Mã HĐ | HD001234 |
| TN | Nhân viên A |
| Bàn | 05 |
| Ngày | 15/08/2026 |
| Giờ vào / Giờ ra | 11:20 / 12:45 |
| Dòng món | theo order thực tế |
| Thành tiền / VAT / Tổng | theo tính toán |
| Ngân hàng | Techcombank |
| Tên Cty | CONG TY TNHH COM NIEU THO NGHIEP |
| STK | 999935888 |
| Địa chỉ footer | địa chỉ đầy đủ của quán |

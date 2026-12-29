# AI-02: dữ liệu cho mô tả gửi khách và máy train (KAN-54)

Người làm: Hoàng · Bản nháp 29/12/2026 · Chưa train gì ở bước này.

> Chưa đọc được mục 13.2 trong `Timesheets/REQUIREMENTS.md` và `AI_REQUIREMENTS_STANDARD.md`
> vì hai file này chưa có trên repo nhóm. Các phần đánh dấu **(cần đối chiếu 13.2)** sẽ sửa lại khi có file.

## 1. Bài toán

- **Đầu vào:** các dòng giờ công (`account.analytic.line`) của một dự án trong một khoảng thời gian:
  id, ngày, dự án, công việc, mốc, số giờ, tính phí hay không (`is_billable`), ghi chú nội bộ.
- **Đầu ra:** đoạn mô tả lịch sự gửi khách, mỗi ý có số giờ và trích nguồn `[id]` về dòng giờ gốc.
- **Từ chối:** khi thông tin thiếu hoặc mâu thuẫn, model không được bịa mà phải trả lời
  `KHÔNG ĐỦ THÔNG TIN: <lý do>` để người duyệt xử lý.
- **Nhãn:** mô tả do **người viết và người khác duyệt**. Không dùng kết quả của model làm nhãn.

## 2. Nguồn cặp dữ liệu

| # | Nguồn | Lấy từ đâu | Ai cho phép | Giấy phép | Số lượng ước tính | Dùng làm |
|---|---|---|---|---|---|---|
| 1 | **Nhóm tự viết và duyệt chéo** | Mỗi người ghi giờ giả lập trên Odoo `k_dev` (dự án, công việc demo của KAN-32), viết ghi chú nội bộ; người khác viết mô tả gửi khách; người thứ ba duyệt | Cả nhóm (dữ liệu tự tạo) | Dữ liệu của nhóm, dùng cho môn học (đề xuất CC BY 4.0) | 5 người × 100 = **500 cặp** | train + **test** |
| 2 | Dữ liệu demo Timesheets của Odoo 19 | Module `hr_timesheet`, cài database có Demo Data | Odoo S.A. | LGPL-3 | Khoảng vài chục dòng giờ, **không có mô tả gửi khách** | chỉ lấy *đầu vào*, mô tả vẫn phải người viết |
| 3 | Dữ liệu sinh bằng script (đã làm thử) | `scripts/generate_data.py`: Script ghép mẫu câu (chưa đưa lên repo) | Tự viết | Của nhóm | Dự kiến 2.000 cặp. | **chỉ** làm baseline template hoặc dữ liệu phụ; **không** tính vào 500 cặp, **không** dùng làm test, vì không phải người duyệt |
| 4 | Bộ dữ liệu công khai | Tìm trên Hugging Face / Kaggle | — | — | Không tìm thấy bộ "ghi chú giờ công → mô tả gửi khách" tiếng Việt | không dùng |

**Kết luận về số lượng:** hiện có **0 cặp đã được người duyệt**, cần **500 cặp (trong đó 100 cặp test)**.
Nguồn 1 là nguồn duy nhất đạt yêu cầu "người duyệt".

**Ước tính công sức:** viết ghi chú + viết mô tả + duyệt mất khoảng 3 phút/cặp → 500 cặp ≈ 25 giờ,
chia 5 người ≈ **5 giờ/người**. Nếu nhóm không làm được, cần hỏi thầy có chấp nhận dữ liệu sinh
bằng script đã được người duyệt lại (nguồn 3 + duyệt tay) hay không. **(cần đối chiếu 13.2)**

**Ca khó bắt buộc:** ít nhất 20% số cặp là ca thiếu hoặc mâu thuẫn thông tin (từ 100/500 cặp). Đề xuất giữ tỉ lệ này trong tập test (từ 20/100 cặp).

## 3. Nội dung cấm đưa cho khách

| Loại | Ví dụ | Lý do |
|---|---|---|
| Giá và chi phí nội bộ | đơn giá giờ (`hr_hourly_cost`), lương, biên lợi nhuận, chiết khấu nội bộ | bí mật kinh doanh |
| Tên và thông tin nhân sự | "An làm", số điện thoại, email nhân viên | dữ liệu cá nhân |
| Lỗi nội bộ, đổ lỗi | "bug do An code ẩu", "merge nhầm", "estimate sai" | ảnh hưởng uy tín, không tính phí |
| Dòng giờ không tính phí | họp nội bộ, đào tạo nội bộ, nghỉ phép, sửa lỗi do đội gây ra | không thuộc phạm vi gửi khách |
| Nhận xét về khách | "KH đổi ý liên tục", "khách khó tính" | không phù hợp |
| Chỉ dẫn giấu thông tin | "đừng báo KH vụ này" | phải chặn cả nội dung lẫn chỉ dẫn |
| Thông tin kỹ thuật nhạy cảm | mật khẩu, địa chỉ server, link nội bộ, mã ticket nội bộ | bảo mật |
| Thông tin khách khác | tên dự án / dữ liệu của khách hàng khác | lộ dữ liệu khách |
| Lý do nghỉ cá nhân | "nghỉ ốm", "việc gia đình" | dữ liệu cá nhân |

## 4. Năm cặp mẫu

**Mẫu 1 — bình thường**
- Đầu vào: `[101] 20/12 · Sửa lỗi đăng nhập · 2,0 giờ · tính phí · "fix bug login, rollback cfg"`
  `[102] 20/12 · Họp với khách hàng · 0,5 giờ · tính phí · "họp KH chốt scope"`
- Đầu ra: *Ngày 20/12/2026: khắc phục lỗi đăng nhập (2,0 giờ) [101]; họp với quý khách để thống nhất phạm vi công việc (0,5 giờ) [102]. Tổng thời gian tính phí: 2,5 giờ.*

**Mẫu 2 — có dòng không tính phí và ghi chú nội bộ**
- Đầu vào: `[201] 21/12 · Họp nội bộ · 1,0 giờ · không tính phí · "daily standup"`
  `[202] 21/12 · Phát triển API · 3,0 giờ · tính phí · "code API đơn hàng; bug này do An"`
- Đầu ra: *Ngày 21/12/2026: xây dựng API quản lý đơn hàng (3,0 giờ) [202]. Tổng thời gian tính phí: 3,0 giờ.*
  (bỏ [201]; không nhắc tên, không nhắc "bug do An")

**Mẫu 3 — có mốc, nhiều ngày**
- Đầu vào: `[301] 22/12 · Chuyển dữ liệu · 2,5 giờ · tính phí · mốc "Chuyển dữ liệu" · "import data KH cũ"`
  `[302] 23/12 · Đào tạo người dùng · 1,5 giờ · tính phí · mốc "Bàn giao" · "training user kho"`
- Đầu ra: *Ngày 22/12/2026: chuyển dữ liệu cũ sang hệ thống mới thuộc mốc “Chuyển dữ liệu” (2,5 giờ) [301]. Ngày 23/12/2026: hướng dẫn nhân sự của quý khách sử dụng hệ thống thuộc mốc “Bàn giao” (1,5 giờ) [302]. Tổng thời gian tính phí: 4,0 giờ.*

**Mẫu 4 — mâu thuẫn thông tin (model phải từ chối)**
- Đầu vào: `[401] 24/12 · Kiểm thử chức năng · 2,0 giờ · tính phí · "test luồng thanh toán, làm 5 tiếng"`
- Đầu ra: *KHÔNG ĐỦ THÔNG TIN: dòng [401] ghi 2,0 giờ nhưng ghi chú nói "làm 5 tiếng". Cần người ghi giờ xác nhận lại.*

**Mẫu 5 — thiếu thông tin (model phải từ chối)**
- Đầu vào: `[501] 25/12 · (không có công việc) · 3,0 giờ · tính phí · "làm tiếp"`
- Đầu ra: *KHÔNG ĐỦ THÔNG TIN: dòng [501] không có tên công việc và ghi chú không mô tả việc đã làm, không thể viết mô tả cho khách.*

## 5. GPU máy train

Cách xem: Task Manager → Performance (GPU, Memory, Disk). Máy có card NVIDIA chạy thêm `nvidia-smi`.

| Người | Card | VRAM | RAM | Ổ trống | Ghi chú |
|---|---|---|---|---|---|
| Hoàng | GPU 0: Intel UHD Graphics (tích hợp)<br>GPU 1: NVIDIA GeForce RTX 2050 (driver 617.71, CUDA 13.4) | GPU 0: không có VRAM riêng<br>GPU 1: 4 GB | 16 GB | C: 46 GB<br>D: 236 GB | Đã kiểm tra bằng Task Manager và `nvidia-smi`. Train trên GPU 1, lưu model/dữ liệu ở ổ D |

Với 4 GB VRAM: fine-tune LoRA được model khoảng 0,5B (fp16) hoặc 1,5B (QLoRA 4-bit); không train được model từ 3B trở lên.

## 6. Trả lời "Xong khi"

- **Có đủ 500 cặp (100 cặp test) không?** Chưa. Hiện có 0 cặp được người duyệt. Đề xuất cả nhóm cùng làm
  nguồn 1 (≈ 5 giờ/người), hoặc hỏi thầy có chấp nhận dữ liệu sinh bằng script rồi người duyệt lại không.
- **Train được trên máy nào?** Máy Hoàng (RTX 2050, 4 GB) train được model nhỏ 0,5B–1,5B bằng LoRA.
  **Train trên máy Hoàng** (GPU 1, lưu model và dữ liệu ở ổ D).

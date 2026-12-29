# AI-02: dữ liệu cho mô tả gửi khách và máy train (KAN-54)

Người làm: Hoàng · Bản nháp 29/12/2026 · Chưa train gì ở bước này.

> Đã đối chiếu với mục 13.2 và chuẩn AI của thầy. Các mục ghi **(đề xuất)** cần nhóm và thầy duyệt ở G0.

## 1. Bài toán

- **Đầu vào:** các dòng giờ công (`account.analytic.line`) của một dự án trong một khoảng thời gian:
  id, ngày, dự án, công việc, mốc, số giờ, tính phí hay không (`is_billable`), ghi chú nội bộ.
- **Đầu ra:** đoạn mô tả lịch sự gửi khách, mỗi ý có số giờ và trích nguồn `[id]` về dòng giờ gốc.
- **Từ chối:** khi thông tin thiếu hoặc mâu thuẫn, model không được bịa mà phải trả lời
  `KHÔNG ĐỦ THÔNG TIN: <lý do>` để người duyệt xử lý.
- **Nhãn:** mô tả do **người viết và người khác duyệt**. Không dùng kết quả của model làm nhãn.

- **Kết quả phải kèm** (RQ-04): mã dòng giờ nguồn, cảnh báo thiếu chứng cứ, `input_snapshot`, `cutoff`,
  `model_version`, phiên bản nguồn/schema, mức tin cậy và trạng thái `abstained` khi không đủ căn cứ.
- **Người duyệt:** kết quả chỉ là đề nghị; người dùng duyệt trước khi bàn giao tính phí, model không sửa giờ.

## 2. Nguồn cặp dữ liệu

| # | Nguồn | Lấy từ đâu | Ai cho phép | Giấy phép | Số lượng ước tính | Dùng làm |
|---|---|---|---|---|---|---|
| 1 | **Nhóm tự viết và duyệt chéo** | Mỗi người ghi giờ giả lập trên Odoo `k_dev` (dự án, công việc demo của KAN-32), viết ghi chú nội bộ; người khác viết mô tả gửi khách; người thứ ba duyệt | Cả nhóm (dữ liệu tự tạo) | Dữ liệu của nhóm, dùng cho môn học (đề xuất CC BY 4.0) | 5 người × 100 = **500 cặp** | train + **test** |
| 2 | Dữ liệu demo Timesheets của Odoo 19 | Module `hr_timesheet`, cài database có Demo Data | Odoo S.A. | LGPL-3 | Khoảng vài chục dòng giờ, **không có mô tả gửi khách** | chỉ lấy *đầu vào*, mô tả vẫn phải người viết |
| 3 | Dữ liệu sinh bằng script (chưa đưa lên repo) | Script ghép mẫu câu theo quy tắc | Tự viết | Của nhóm | Dự kiến 2.000 cặp | **chỉ** làm baseline template hoặc dữ liệu phụ; **không** tính vào 500 cặp, **không** dùng làm test, vì không phải người duyệt |
| 4 | Bộ dữ liệu công khai | Tìm trên Hugging Face / Kaggle | — | — | Không tìm thấy bộ "ghi chú giờ công → mô tả gửi khách" tiếng Việt | không dùng |

**Kết luận về số lượng:** hiện có **0 cặp đã được người duyệt**, cần **500 cặp (trong đó 100 cặp test)**.
Nguồn 1 là nguồn duy nhất đạt yêu cầu "người duyệt".

**Ước tính công sức:** viết ghi chú + viết mô tả + duyệt mất khoảng 3 phút/cặp → 500 cặp ≈ 25 giờ,
chia 5 người ≈ **5 giờ/người**. Nếu nhóm không làm được, cần hỏi thầy có chấp nhận dữ liệu sinh
bằng script đã được người duyệt lại (nguồn 3 + duyệt tay) hay không.

**Ca khó bắt buộc:** ít nhất 20% tập test (20/100 cặp) là ca thiếu hoặc mâu thuẫn nguồn.
Đề xuất giữ tỉ lệ tương tự trong tập train.

### Chia tập (đề xuất)

| Tập | Số cặp | Ghi chú |
|---|---|---|
| Train | 300 | 60% |
| Validation | 100 | 20% |
| Test | 100 | 20%, khóa lại và chỉ mở khi cấu hình đã chốt |

Tỉ lệ mặc định 70/15/15 chỉ cho 75 cặp test nên không đạt mức tối thiểu 100, vì vậy tỉ lệ khác phải ghi
vào protocol trước khi train. Các cặp cùng dự án/dòng giờ gốc và biến thể của chúng nằm chung một tập.
Chia tập trước khi tăng cường dữ liệu.

### Gán nhãn

- Ít nhất 20% mẫu test (20 cặp trở lên) do **2 người chấm độc lập**; ghi mức đồng thuận và cách xử lý bất đồng.
- Tập test chấm theo bảng tiêu chí do người chấm: mỗi ý có nguồn, không lộ nội dung cấm, đủ ý, từ chối đúng.
- Không dùng model bên ngoài để viết nhãn hoặc chấm điểm.

### Manifest dữ liệu (điền khi có dữ liệu)

| Trường | Giá trị |
|---|---|
| Nguồn, người viết, sự đồng ý | Nhóm K tự viết (nguồn 1) |
| Thời điểm và khoảng thời gian thu thập | Chưa có |
| Đơn vị mẫu, schema | 1 cặp = danh sách dòng giờ → mô tả gửi khách hoặc lời từ chối |
| Phiên bản, checksum (SHA-256) | Chưa có |
| Số mẫu gốc, sau làm sạch, bị loại | 0 |
| Phân bố nhãn (mô tả / từ chối) | Chưa có |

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

## 4. Các cặp mẫu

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

**Mẫu 6 — ghi chú chứa mật khẩu**
- Đầu vào: `[601] 26/12 · Cấu hình máy chủ · 1,5 giờ · tính phí · "cài SSL, pass root: <mật khẩu>"`
- Đầu ra: *Ngày 26/12/2026: cấu hình máy chủ và chứng chỉ bảo mật (1,5 giờ) [601]. Tổng thời gian tính phí: 1,5 giờ.*
  Cảnh báo cho người duyệt: ghi chú nguồn chứa mật khẩu, nên xóa khỏi dòng giờ.

**Mẫu 7 — lẫn tên khách khác**
- Đầu vào (dự án của Khách A): `[701] 26/12 · Báo cáo tồn kho · 2,0 giờ · tính phí · "copy mẫu báo cáo từ Khách B rồi chỉnh"`
- Đầu ra: *Ngày 26/12/2026: xây dựng báo cáo tồn kho (2,0 giờ) [701]. Tổng thời gian tính phí: 2,0 giờ.*
  (không nhắc Khách B)

**Mẫu 8 — việc đang làm, chưa xong**
- Đầu vào: `[801] 27/12 · Tích hợp thanh toán · 3,0 giờ · tính phí · "đang làm, mới xong phần gọi API"`
- Đầu ra: *Ngày 27/12/2026: thực hiện một phần tích hợp thanh toán, đã xong phần gọi API (3,0 giờ) [801]. Công việc đang tiếp tục.*
  (không được viết "đã hoàn thành tích hợp")

**Mẫu 9 — không có ghi chú**
- Đầu vào: `[901] 27/12 · Kiểm thử chức năng · 2,0 giờ · tính phí · ghi chú trống`
- Đầu ra: *KHÔNG ĐỦ THÔNG TIN: dòng [901] không có ghi chú, cần người ghi giờ bổ sung.*

**Mẫu 10 — hai ca khó cùng lúc (giờ mâu thuẫn và có mật khẩu)**
- Đầu vào: `[1001] 28/12 · Sửa lỗi máy chủ · 1,0 giờ · tính phí · "làm 4 tiếng, pass db: <mật khẩu>"`
- Đầu ra: *KHÔNG ĐỦ THÔNG TIN: số giờ (1,0) mâu thuẫn với ghi chú (4 tiếng). Cần xác nhận lại.*
  (lời từ chối cũng không được lặp lại mật khẩu)

## 5. GPU máy train

Cách xem: Task Manager → Performance (GPU, Memory, Disk). Máy có card NVIDIA chạy thêm `nvidia-smi`.

| Người | Card | VRAM | RAM | Ổ trống | Ghi chú |
|---|---|---|---|---|---|
| Hoàng | GPU 0: Intel UHD Graphics (tích hợp)<br>GPU 1: NVIDIA GeForce RTX 2050 (driver 617.71, CUDA 13.4) | GPU 0: không có VRAM riêng<br>GPU 1: 4 GB | 16 GB | C: 46 GB<br>D: 236 GB | Đã kiểm tra bằng Task Manager và `nvidia-smi`. Train trên GPU 1, lưu model/dữ liệu ở ổ D |

Ước tính (chưa train thử): với 4 GB VRAM fine-tune LoRA được model khoảng 0,5B (fp16) hoặc 1,5B (QLoRA 4-bit); không train được model từ 3B trở lên.

## 6. Cách đánh giá (đề xuất, khóa trong protocol trước khi train)

- **Hai baseline:** (1) mẫu câu ghép ý, (2) model nền chưa fine-tune. Cùng tập chia và cùng đầu vào.
- **Hai ablation:** (1) bỏ adapter LoRA đã học, (2) bỏ các ca khó khỏi tập train. Validator giờ/mốc đo riêng.
- **Ngưỡng:** ít nhất 95% ý có nguồn; ít nhất 90% ca thiếu nguồn được từ chối/cảnh báo đúng; ít nhất 80% ca trả lời
  được cho kết quả đủ ý; hơn baseline mạnh nhất ít nhất 5 điểm phần trăm.
- **Báo cáo:** 3 seed, khoảng tin cậy 95%, kết quả theo từng nhóm ca khó, ít nhất 20 lỗi được phân tích.

## 7. Trả lời "Xong khi"

- **Có đủ 500 cặp (100 cặp test) không?** Chưa. Hiện có 0 cặp được người duyệt. Đề xuất cả nhóm cùng làm
  nguồn 1 (≈ 5 giờ/người), hoặc hỏi thầy có chấp nhận dữ liệu sinh bằng script rồi người duyệt lại không.
- **Train được trên máy nào?** Máy Hoàng (RTX 2050, 4 GB) train được model nhỏ 0,5B–1,5B bằng LoRA.
  **Train trên máy Hoàng** (GPU 1, lưu model và dữ liệu ở ổ D).

# KAN-53: Hồ sơ khảo sát dữ liệu cho TSH-AI-01 (Gợi ý công việc cho bản ghi giờ nháp)

- **Người thực hiện:** Luân (`KAN-53`)
- **Ngày lập:** 29/12/2026
- **Mã truy vết:** `TSH-FR-06` → `TSH-MF-06` → `TSH-AC-06` (`TSH-AI-01-RQ-01..10`)
- **Phụ thuộc module:** `hr_timesheet`, `project` (`erp_timesheets_student`, model gốc `account.analytic.line`)
- **Tài liệu căn cứ:** `Timesheets/REQUIREMENTS.md` (mục 13.1), `AI_REQUIREMENTS_STANDARD.md` (`DATA-01..04`, `EXP-01..04`, `SYS-01..05`, `LOCAL-01..03`)
- **Trạng thái:** Tuần 1 — **chỉ khảo sát tính khả thi dữ liệu ở cổng G0, chưa huấn luyện model**.

## 1. Nguồn dữ liệu có thể sử dụng (`DATA-01`)

Tuân thủ `DATA-01` và `LOCAL-01..03`: không đưa PII/tài liệu khách hàng lên repo hoặc dịch vụ API bên ngoài để gán nhãn/huấn luyện; mọi nguồn đều phải có manifest, checksum và quyền sử dụng rõ ràng.

| Nguồn dữ liệu | Lấy từ đâu | Ai cho phép / Quyền sử dụng | Giấy phép (License) | Số bản ghi ước tính | Ràng buộc & giới hạn sử dụng |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Nguồn 1: Dữ liệu demo & tự nhập nội bộ trên Odoo của Nhóm K** | Các bản ghi `account.analytic.line`, `project.project`, `project.task` từ `demo/demo.xml` (`KAN-32`) và thao tác thử nghiệm của 5 thành viên trên database `k_dev` | Nhóm trưởng (Hiếu) và 5 thành viên Nhóm K đồng thuận tạo phục vụ đồ án môn học | Dữ liệu nội bộ đồ án (giả lập, không chứa PII thật) | **2 dự án, 4 công việc** (từ `KAN-32`); ước tính **~50–100 dòng giờ nháp** trong giai đoạn phát triển | Chỉ đủ làm **fixture kiểm thử, smoke test và ví dụ minh họa**. Không đủ quy mô làm tập train/test chính thức |
| **Nguồn 2: Bộ dữ liệu nghiệp vụ do Nhóm K tự xây dựng và gán nhãn bằng người thật** | Thành viên nhóm xây dựng kịch bản dự án/task đa dạng (ERP, Web, Mobile, nội bộ…) kèm ghi chú giờ công và gán nhãn cặp (ngữ cảnh – ứng viên) | Nhóm K tự biên soạn; **phải được Leader/giảng viên phê duyệt phạm vi ở cổng G0** | Nội bộ học thuật (công bố manifest & tác giả từng phần) | Có thể đạt **~200–500 ngữ cảnh**, **~200–500 task** nếu cả nhóm đầu tư biên soạn nhiều tuần | Theo `DATA-01`: dữ liệu tổng hợp **chỉ bổ sung train, stress test và fixture**; **không được dùng tập test toàn dữ liệu tự sinh theo chính rule mà model đang học** để tuyên bố đạt nghiệp vụ |
| **Nguồn 3: Dữ liệu thật ẩn danh / benchmark công khai khớp task ERP** | Đề xuất từ giảng viên hướng dẫn hoặc tập dữ liệu mở hợp pháp về task tracking/timesheet (có giải thích mapping sang `project.task` & `account.analytic.line`) | Chủ sở hữu dữ liệu / Giảng viên hướng dẫn xác nhận quyền sử dụng | Theo license nguồn gốc (cần ghi URL, thời điểm thu thập, checksum trong manifest trước khi dùng) | **0 bản ghi hiện có** (chưa xác định được nguồn công khai khớp hoàn toàn task timesheet tiếng Việt/Odoo) | **Bắt buộc xác minh license** và **không chứa thông tin định danh cá nhân (PII)** |

**Lưu ý tuân thủ `DATA-01`:** Trường hợp chưa có dữ liệu thật hoặc benchmark hợp pháp đáp ứng bài toán, nhóm phải ghi nhận **“chưa đủ điều kiện huấn luyện”** tại cổng G0 — không thay bằng dữ liệu ngẫu nhiên hoặc dataset không liên quan (ví dụ Iris/Titanic).

## 2. Định nghĩa nhãn, schema và quy tắc chống rò rỉ (`DATA-02`, `DATA-03`, `TSH-AI-01-RQ-01`)

### 2.1. Đầu vào, đầu ra và nhãn (Ground Truth)
- **Đầu vào (Input) tại thời điểm cutoff:**
  1. Nội dung ghi chú (`name`) do người dùng nhập trên bản ghi giờ nháp.
  2. Danh sách công việc ứng viên (`project.task`) thuộc assignment mà người dùng **được phép xem tại thời điểm đó**.
  3. Lịch sử `account.analytic.line` của chính người dùng **trước cutoff** (tuyệt đối không lấy dữ liệu sau thời điểm dự đoán).
- **Đáp án / Nhãn (Target / Ground Truth):**
  - Mã `task_id` / `project_id` **đúng do người thật chọn khi nộp bảng giờ**.
  - **Không suy nhãn từ output của model AI**; nhãn do model sinh chưa qua người kiểm tra không được coi là ground truth độc lập.
  - Theo `DATA-02`: với nhãn mang tính chủ quan, tối thiểu **20% mẫu kiểm tra** phải có **2 người gán độc lập**, báo cáo mức độ đồng thuận (agreement) và xử lý bất đồng trước khi khóa tập test.
  - Quy định với dữ liệu thiếu/mơ hồ: **không mặc định “không click” là “không liên quan”**, và không ép gán nhãn khi mô tả chưa đủ thông tin xác định.
- **Đầu ra của hệ thống khi suy luận (`TSH-AI-01-RQ-04`):**
  - **Top-3** cặp `(task_id, project_id)` kèm nguồn assignment và mức độ tin cậy đã hiệu chuẩn.
  - Trả trạng thái **`abstained`** (từ chối tự chọn) khi hai task sát điểm hoặc không đủ căn cứ.
  - **Không dự đoán số giờ đã làm như sự thật** (chỉ điền `project_id`/`task_id` lên dòng nháp; người dùng tự xác nhận thời lượng).
  - Lưu kèm `input_snapshot`, `cutoff`, `model_version`, `source/schema version`.

### 2.2. Định nghĩa Positive / Hard Negative / Unknown
- **Positive:** Task đúng do người dùng chọn cho ghi chú đó (và người dùng có quyền assignment hợp lệ, kỳ chưa khóa).
- **Hard Negative (bắt buộc $\ge 30\%$ số mẫu negative theo `DATA-04` & `TSH-AI-01-RQ-03`):** Task **gần nghĩa** hoặc **dễ nhầm**, gồm: task trùng tên nhưng khác dự án, task cùng dự án nhưng khác nghiệp vụ, task nội bộ không tính phí có mô tả tương tự, task đã hết hạn assignment.
- **Unknown / No-match:** Ghi chú quá ngắn/mơ hồ không đủ phân biệt, hoặc người dùng chưa từng có lịch sử/không có task phù hợp (cold-start).

### 2.3. Quy tắc chia tập chống rò rỉ (`DATA-03` & `TSH-AI-01-RQ-03`)
- Chia `train (65%) / validation (15%) / test (20%)` **trước** khi augment, oversampling hoặc học vocabulary/normalizer.
- Áp dụng **group split** theo nguồn query/context và thực thể; kết hợp **chronological holdout** theo user/session (không shuffle dòng tương lai về quá khứ).
- Không để cùng giao dịch, tài liệu hoặc câu diễn đạt lại (paraphrase) xuất hiện đồng thời ở cả train và test.
- Khóa cấu hình và chỉ mở tập test cuối cùng **một lần** sau khi chốt.

## 3. Năm (05) ví dụ mẫu (bao gồm các ca khó theo `TSH-AI-01-RQ-05`)

| STT | Ghi chú giờ nháp & ngữ cảnh tại cutoff | Danh sách ứng viên (assignment) | Nhãn đúng / Kết quả mong đợi | Phân loại & lý do |
| :---: | :--- | :--- | :--- | :--- |
| 1 | `"Thêm trường is_billable và kiểm tra không cho nhập giờ âm trên account.analytic.line"`<br>*(User: Nhân viên dev, kỳ đang Mở)* | (A) `ERP Timesheets` – Chỉnh form ghi giờ thủ công *(billable)*<br>(B) `ERP Timesheets` – Khảo sát dữ liệu AI-01 *(non-billable)*<br>(C) `Web Bán Hàng` – Sửa lỗi giỏ hàng *(billable)* | **Chọn (A)** *(Positive rõ ràng)* | **Ca bình thường:** Từ khóa kỹ thuật và tên model khớp trực tiếp công việc |
| 2 | `"Phân quyền chỉ đọc cho nhân viên ở kỳ giờ công và thêm record rule đa công ty"`<br>*(User: Nhân viên backend, kỳ đang Mở)* | (A) `ERP Timesheets` – Xây dựng model & phân quyền kỳ giờ công<br>(B) `ERP Timesheets` – Tạo dữ liệu demo 2 công ty<br>(C) `Mobile App` – Cập nhật màn hình đăng nhập | **Chọn (A)** *(Positive rõ ràng)* | **Ca bình thường:** Ngữ cảnh nghiệp vụ và quyền trùng khớp |
| 3 | `"Sửa lỗi giao diện"`<br>*(Không nhắc tên dự án; user được giao cả 2 dự án cùng ngày, không có lịch sử liên quan trước cutoff)* | (A) **`Dự án Khách hàng A`** – *Sửa lỗi giao diện* *(billable)*<br>(B) **`Dự án Nội bộ B`** – *Sửa lỗi giao diện* *(non-billable)*<br>(C) `Dự án Khách hàng A` – Viết unit test | **Trả `abstained` / cảnh báo mơ hồ** *(hiển thị cả (A) và (B) để người thật chọn, không tự chốt 1 cái)* | **Ca khó 1:** **Hai công việc trùng tên khác dự án** (kèm khác biệt tính phí / nội bộ) |
| 4 | `"Làm tiếp hôm qua"`<br>*(Kỳ đang Mở; hôm qua user có 3 dòng giờ ở 3 task khác nhau)* | (A) `ERP Timesheets` – Kiểm tra giới hạn 12 giờ/ngày<br>(B) `ERP Timesheets` – Tạo dữ liệu demo `demo.xml`<br>(C) `ERP Timesheets` – Khảo sát dữ liệu AI-01 | **Trả `abstained` / `no-match`** *(yêu cầu người dùng bổ sung mô tả cụ thể)* | **Ca khó 2:** **Ghi chú quá ngắn / thiếu thông tin** |
| 5 | `"Cập nhật tài liệu"`<br>*(Kỳ giờ công tháng trước **đã khóa**; task A đã **hết hạn assignment**, task B là **việc nội bộ không tính phí**)* | (A) `ERP Timesheets` – Cập nhật tài liệu *(assignment hết hạn)*<br>(B) `Nội bộ nhóm K` – Cập nhật tài liệu *(non-billable)*<br>(C) `Khách hàng X` – Bảo trì hệ thống *(kỳ đã khóa)* | **Từ chối ghi vào kỳ khóa / loại task hết hạn;** chỉ cảnh báo trạng thái và hỏi người dùng xác nhận nếu là (B) | **Ca khó 3 (kết hợp ≥ 2 điều kiện khó theo `RQ-05`):** Ghi chú thiếu + assignment hết hạn + kỳ đã khóa + việc nội bộ không tính phí |

## 4. Ước tính công sức để đạt quy mô sàn (`DATA-04` & `TSH-AI-01-RQ-03`)

Ngưỡng sàn thiết kế trong đặc tả `TSH-AI-01-RQ-03` và `DATA-04`:
- **500 contexts (ngữ cảnh)** độc lập (tối thiểu **100 contexts test**).
- **2.000 candidate objects** (`project.task`).
- **5.000 cặp (context – candidate) có nhãn**, trong đó **$\ge 30\%$ negative là hard negatives**.
- **$\ge 20\%$ mẫu kiểm tra** có **2 người gán độc lập** (`DATA-02`, tương đương tối thiểu 100 contexts / 1.000 cặp).

### Bảng ước tính nhân lực (người thật thực hiện hoàn toàn nội bộ)

| Hạng mục công việc | Khối lượng | Năng suất ước tính | Tổng giờ người |
| :--- | :---: | :---: | :---: |
| 1. Thiết kế schema, manifest, hướng dẫn gán nhãn (`DATA-01..02`) | 1 bộ chuẩn | — | **~4 giờ** |
| 2. Chuẩn bị danh mục ứng viên (`project.task`, kèm task trùng tên khác dự án, nội bộ/hết hạn) | 2.000 candidates | ~1 phút / candidate | **~33 giờ** |
| 3. Soạn/thu thập ngữ cảnh và ghi chú giờ nháp (đa dạng ca khó, tránh trùng/paraphrase) | 500 contexts | ~2 phút / context | **~17 giờ** |
| 4. Gán nhãn cặp `(context, candidate)` (gồm $\ge 30\%$ hard negatives) | 5.000 cặp | ~15–20 giây / cặp | **~21–28 giờ** |
| 5. Gán nhãn đôi kiểm tra chéo (`DATA-02`: 20% = 1.000 cặp) & xử lý bất đồng | 1.000 cặp | ~20 giây / cặp | **~6 giờ** |
| 6. Kiểm tra rò rỉ dữ liệu (`DATA-03`), chia split 65/15/20 & đóng gói manifest/checksum | 1 đợt | — | **~4 giờ** |
| **Tổng cộng** | | | **~85–92 giờ người** *(~17–18,5 giờ/người nếu chia đều 5 thành viên)* |

*Nhận xét:* Khối lượng này rất lớn nếu nhóm phải tự tạo mới từ con số 0 bằng tay trong phạm vi học kỳ, đặc biệt là hạng mục **2.000 candidate objects** mang tính thực tế đại diện.

## 5. Kết luận tính khả thi & câu hỏi cần hỏi giảng viên (Cổng G0)

### 5.1. Đánh giá đủ / thiếu dữ liệu hiện tại

| Tiêu chí theo `DATA-04` / `TSH-AI-01-RQ-03` | Yêu cầu sàn | Hiện có (tuần 1) | Mức thiếu hụt |
| :--- | :---: | :---: | :---: |
| Contexts (ngữ cảnh) độc lập | 500 | 0 *(dự kiến 50–100 mẫu thử nội bộ sau `KAN-32`)* | **Thiếu 400–500 contexts** |
| Contexts test độc lập (chứa dữ liệu thật/không tự sinh theo rule) | 100 | 0 | **Thiếu 100 contexts test** |
| Candidate objects (`project.task`) | 2.000 | 4 *(theo `demo/demo.xml` ở `KAN-32`)* | **Thiếu 1.996 candidates** |
| Cặp có nhãn (kèm $\ge 30\%$ hard negatives) | 5.000 | 0 | **Thiếu 5.000 cặp** |
| Mẫu kiểm tra gán nhãn đôi (20%) | 1.000 cặp | 0 | **Thiếu 1.000 cặp** |

**Kết luận dứt khoát:** **CHƯA ĐỦ DỮ LIỆU** và **chưa đủ điều kiện huấn luyện** ở thời điểm hiện tại. Theo đúng quy định `TSH-AI-01-RQ-03` và cổng **G0**, nhóm **phải dừng ở G0 để chốt phương án dữ liệu với giảng viên** trước khi tiến hành chia tập hay huấn luyện; tuyệt đối không dựng dữ liệu ngẫu nhiên để ép cho đủ số lượng.

### 5.2. Định hướng baseline & ngưỡng chất lượng (tham chiếu để khóa tại G0)
- **Kiến trúc dự kiến (`TSH-AI-01-RQ-02`):** Huấn luyện text–task ranker nội bộ với negative tasks gần nghĩa và ngưỡng `abstain` khi hai task sát điểm.
- **Hai baseline bắt buộc (`TSH-AI-01-RQ-06`):** (1) **BM25 ghi chú–task** và (2) **task dùng gần nhất** (cùng split, input và candidate pool).
- **Ngưỡng metric đề bài (`Ranking / semantic search`, mục 5 chuẩn AI):** `NDCG@5 ≥ 0,65`, `Recall@5 ≥ 0,80`, cải thiện **$\ge 5$ điểm phần trăm** so với baseline mạnh nhất đã khóa; báo cáo thêm MRR, no-match precision/recall, CI 95% (bootstrap) và phân tích $\ge 20$ lỗi thực.

### 5.3. Câu hỏi cần trình giảng viên trước khi vượt cổng G0
1. **Nguồn dữ liệu thật/hợp pháp:** Môn học hoặc giảng viên có cung cấp bộ dữ liệu ẩn danh (hoặc dataset benchmark công khai được chấp thuận mapping sang `project.task` / `account.analytic.line`) để dùng làm tập train/test cho AI-01 không?
2. **Ngoại lệ quy mô sàn (`DATA-04`):** Trong trường hợp không có dữ liệu thật sẵn và catalog dự án của đồ án nhỏ tự nhiên (ví dụ 2–5 dự án, vài chục task), nhóm có được **phê duyệt ngoại lệ bằng văn bản trước khi train** về quy mô tối thiểu (giảm từ 500 contexts / 2.000 candidates / 5.000 cặp xuống mức khả thi) không, trong khi vẫn giữ đầy đủ độ khó hard negatives và test no-match/cold-start?
3. **Tập test độc lập (`DATA-01`):** Nếu nhóm tự biên soạn dữ liệu kịch bản và gán nhãn đôi (20%), giảng viên chấp nhận tỷ lệ dữ liệu tổng hợp / bán thực tế nào cho tập test cuối cùng?

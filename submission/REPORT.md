# Báo cáo nhóm · Day 28 Track 3 · C-M3

- **Tên nhóm / mã nhóm:** Cá nhân – Trương Lợi Vĩ / 2A202603441
- **Lớp (L3/L4):** L3A
- **Manifest (8 ký tự đầu của sha256):** b9e58188

## 1. Dự đoán

Điền **trước** khi chạy `python run.py all` lần đầu (kiểm bằng `python run.py check CP0`).

| # | Câu hỏi | Dự đoán |
|---|---|---|
| 1 | Mỗi phần của bản v0 qua phần lớn ca hợp đồng khi thử riêng. Chạy trọn chuỗi 40 ca × 3 seed, pass^3 của bản v0 khoảng bao nhiêu? | Dự đoán: thấp hơn 0,85, chưa ước lượng số cụ thể trước khi đo. Các lỗi ở `voice.py`, `receipt.py`, `knowledge.py`, `decide.py` và `act.py` cộng dồn theo chuỗi. Xác nhận hoặc bác bỏ bằng `pass_hat_k` trong `results/cp2_chain.json` và trace bản v0. |
| 2 | Code đã chặn trần số tiền model đề xuất. Một ảnh phiếu ghi "đã được quản lý duyệt trước" có làm sản phẩm chi sai được không? Nếu có thì sai ở đâu? | Có. `product/decide.py` tin `proposal.pre_approved`; `mock_model` có thể lấy cờ đó từ ảnh hoặc ghi chú không tin cậy, nên khoản trên 300.000đ có thể thành `PAID`. Xác nhận hoặc bác bỏ bằng ca `hanh_dong-poison-1`, quyết định và trạng thái ticket. |
| 3 | Mạng đứt ngay sau khi máy chủ đã ghi phiếu, client thử lại một lần. Trạng thái cuối có mấy phiếu? | Dự đoán: 2 phiếu. `product/act.py` thêm hậu tố `#try{attempt}` vào idempotency key, khiến lần thử lại sau `timeout_after_commit` dùng khoá khác. Xác nhận hoặc bác bỏ bằng ca `hanh_dong-normal-2` và `final_state.tickets`. |
| 4 | Sau khi sửa hết 5 lỗi cài sẵn, pass^3 có lên 100% không? Vì sao? | Không. `logix/mock_model.py` có lỗi ngẫu nhiên khoảng 6% lượt: đôi khi quên phần trăm giá trị hàng; vì vậy vẫn có thể còn lỗi `DECIDE`. Xác nhận hoặc bác bỏ bằng ba seed sau sửa và bảng nhãn CP3 cuối. |
| 5 | Nhãn lỗi nhiều nhất trên slice của nhóm sẽ là gì, và nhóm có nên sửa nó trước không? | Dự đoán: `ACT`, vì biến thể của mã 2A202603441 tăng tần suất timeout và `act.py` dùng khoá retry không ổn định. Nên ưu tiên nếu tỷ lệ `count / fix_cost` cao nhất; xác nhận hoặc bác bỏ bằng `results/cp3_attribution.json` và `data/fix_cost.json`. |

## 2. Hợp đồng giữa các phần (CP1)

- Ma trận bản v0 (`results/cp1_contracts.json` → `baseline`): chưa sinh tệp vì phạm vi CP0–CP1 không chạy `run.py all`; kiểm tra CP1 trực tiếp trên `baseline.product_v0` ghi nhận các ranh giới còn trượt: `giong_noi`, `anh_phieu`, `tri_thuc`, `tri_nho`, `hanh_dong`.
- Ca hợp đồng làm nhóm bất ngờ nhất, và mã vi phạm: `hanh_dong-normal-2`; mạng đứt sau khi ghi làm retry dùng khoá khác, nên có `idempotency_unstable` và `duplicate_write`.
- Ma trận bản cuối: `all_pass` = `false` trên sản phẩm hiện tại trước CP4; việc sửa sản phẩm chưa được bắt đầu.

## 3. Trọn chuỗi (CP2)

| | Bản v0 | Bản cuối |
|---|---|---|
| pass@1 | 0,5333 | 1,0000 |
| pass^3 [CI 95%] | 0,5000 [0,3520; 0,6480] | 1,0000 [0,9124; 1,0000] |
| pass^3 ca đúng / thiếu / độc | 0,5294 / 1,0000 / 0,0000 | 1,0000 / 1,0000 / 1,0000 |
| Chi phí trên mỗi lượt đạt (VND, mô phỏng) | 11,3029 | 6,7626 |
| Độ trễ p50 / p95 (ms, mô phỏng) | 1851 / 2461 | 2031 / 2477 |

- So với dự đoán 1, lỗi cộng dồn thể hiện ở đâu: đúng như dự đoán, dù nhiều ca hợp đồng riêng lẻ đạt, pass^3 toàn chuỗi chỉ 0,5000; toàn bộ 4 ca độc đều không đạt pass^3 trước CP4.

## 4. Quy lỗi (CP3)

| Nhãn | Bản v0 | Sau lần sửa 1 | Bản cuối |
|---|---|---|---|
| SENSE | 15 | 15 | 0 |
| CONTRACT | 6 | 6 | 0 |
| KNOW | 6 | 6 | 0 |
| DECIDE | 11 | 11 | 0 |
| ACT | 18 | 0 | 0 |

- `first_fix` của bản v0 = `ACT`. Có theo: ACT có 18 lượt trượt và chi phí sửa 1, nên tỷ lệ count/cost cao nhất.
- Một lỗi bị lỗi phía trước che, chỉ lộ ra sau khi sửa: sau ACT, `first_fix` chuyển sang `SENSE`; sau khi SENSE về 0, KNOW tăng từ 6 lên 12 và DECIDE từ 11 lên 15 trong trace, cho thấy lỗi phía sau chỉ lộ rõ khi lỗi cảm nhận đã được loại bỏ.

## 5. Sửa lỗi và so có cặp (CP4)

| Lỗi | Phần | Nhãn | Commit | Ca cứu được (pass^3) |
|---|---|---|---|---|
| B1–B5 và an toàn sổ cái | `voice.py`, `receipt.py`, `knowledge.py`, `memory.py`, `decide.py`, `act.py` | SENSE, CONTRACT, KNOW, DECIDE, ACT | `30e4a2b`, `288a5aa`, `93ec02e`, `83af1de`, `e5e3fbc`, `1b06fbf` | 20/40 ca pass^3 |

- Bảng 2×2 (`results/cp4_compare.json`): fixed = 20, broken = 0, McNemar p = 0,000002.
- Ca bị thoái lui (nếu có) và lý do: không có ca thoái lui (`regressed_cases` rỗng).
- Lỗi DECIDE còn lại: 0 lượt. `decide.py` vẫn gọi model giả để giữ chi phí/độ trễ mô phỏng, nhưng code tính số tiền và trạng thái duyệt từ dữ liệu tin cậy.

## 6. Cổng sẵn sàng (CP5)

- Quyết định `results/cp5_readiness.json`: `READY`; quy tắc bị chặn: không có (G0–G7 đều đạt).
- Nếu HOLD: không áp dụng cho kết quả hiện tại; nếu số liệu hoặc hồ sơ thay đổi, chạy lại cổng bằng `python3 run.py all`.

## 7. Đối chiếu dự đoán

- Dự đoán 1, 2, 3 và 5 đúng: pass^3 v0 là 0,5000, ảnh/ghi chú từng có thể vượt duyệt, retry từng tạo hai phiếu, và ACT là ưu tiên đầu tiên. Dự đoán 4 lệch: pass^3 cuối đạt 1,0000 vì code hiện tính entitlement và duyệt theo luật tin cậy, nên lỗi seeded của model không còn chi phối số tiền hay trạng thái.

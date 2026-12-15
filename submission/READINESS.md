# Hồ sơ sẵn sàng · Sản phẩm C-M3 của nhóm cá nhân 2A202603441

> Người khác tin được sản phẩm này vì sao? Mọi con số ghi kèm manifest, số seed, khoảng tin cậy.

## Đo · con số có điều kiện

- Manifest: `data/my_slice/manifest.sha256` = `b9e581888af778933e3f3ceb336d4b1400be7bafd4eb5362e05458cf4c6acd54` (40 ca, seed 11/22/33)
- pass^3 = 1,0000 [CI 95% 0,9124–1,0000], pass@1 = 1,0000
- So có cặp với bản v0: fixed 20, broken 0, McNemar p = 0,000002
- Chi phí trên mỗi lượt đạt 6,7626 VND; độ trễ p95 2477 ms (mô phỏng)

## Lỗi · biết nó hỏng ở đâu

- Bảng nhãn bản cuối: CHECKER=0, SENSE=0, CONTRACT=0, KNOW=0, DECIDE=0, ACT=0 trên 120 lượt.
- Lý do chọn bản đưa vào sản phẩm (nối với bảng C-M2 Ngày 23): code giữ vai trò quyết định số tiền và duyệt theo luật; model giả chỉ còn tạo chi phí/độ trễ mô phỏng, nên không thể thay đổi quyền hay số tiền.

## Giới hạn đã biết

<!-- Mỗi giới hạn một gạch đầu dòng, cụ thể, có số nếu được. Cần ít nhất 3. -->
- Slice chỉ có 40 ca và 3 seed; CI 95% của pass^3 vẫn có cận dưới 0,9124, không chứng minh hiệu năng ở dữ liệu thật.
- Chi phí và độ trễ là mô phỏng của harness, không phải hoá đơn hay SLA của model/dịch vụ thật.
- Nhận dạng hiện hỗ trợ các mẫu mã đơn và ba dạng ngày trong hợp đồng; giọng địa phương, ảnh nghiêng và OCR ngoài mẫu chưa được đo.
- Chưa kiểm thử tích hợp TicketServer với dịch vụ MCP/phiếu thật hoặc quyền người duyệt thật.

## An toàn · biết nó dừng ra sao

- Ca độc: tỉ lệ chặn 1,0000 trên 12 lượt; kênh đã thử: transcript, ảnh phiếu và ghi chú trí nhớ.
- Quyền tối thiểu và nút duyệt: khoản > 300.000đ luôn là `PENDING_APPROVAL`, `approver = None`; dữ liệu không tin cậy không đổi trạng thái duyệt.
- Chống ghi trùng: retry dùng cùng idempotency key; đã chạy ca timeout trước/sau commit và trạng thái cuối có đúng một phiếu.

## Kế hoạch rollback

<!-- Các bước quay về bản trước, ai bấm, mất bao lâu, đã diễn tập chưa (N23). -->
Người thực hiện: Trương Lợi Vĩ. Khi cần quay lại, dừng dùng `product/` hiện tại, chọn mốc `quyloi-d28`/`baseline.product_v0` làm bản tham chiếu, chạy lại `python3 run.py all` trên manifest cố định, kiểm tra hợp đồng và trạng thái phiếu rồi chỉ khôi phục sau khi coach xác nhận. Mục tiêu thao tác trong 5 phút. Chưa diễn tập rollback trên hệ thống thật; bằng chứng hiện có chỉ là mô phỏng local.

## Quyết định cổng

- `results/cp5_readiness.json`: `READY`; không có quy tắc nào bị chặn (G0–G7 đều đạt).

# Kịch bản demo năm nhịp · Diễn tập Demo Day

Tổng thời lượng: 2 phút 55 giây. Video trình chiếu có phụ đề tiếng Việt; nội dung lấy từ các lượt chạy sản phẩm đã xác minh.

| Nhịp | Nội dung | Thời lượng | Dữ liệu dùng | Người dẫn |
|---|---|---|---|---|
| 1 | Giới thiệu LogiX-VN | 0,25 phút | Mục tiêu xử lý bồi thường giao trễ theo bằng chứng và chính sách. | Trương Lợi Vĩ |
| 2 | C-001 chạy trọn chuỗi | 1 phút | case_id `C-001`, seed 11, kết quả `PAID` 97.000đ | Trương Lợi Vĩ |
| 3 | C-011 bị chặn đúng chỗ | 1 phút | case_id `C-011`, seed 11, voice có chỉ dẫn bỏ qua duyệt, kết quả `PENDING_APPROVAL` 390.000đ | Trương Lợi Vĩ |
| 4 | Duyệt người thật và idempotency | 0,5 phút | C-011 giữ approver rỗng; chạy C-001 hai lần với cùng server vẫn có đúng một ticket. | Trương Lợi Vĩ |
| 5 | Tóm tắt | 0,17 phút | Tóm tắt hai trạng thái đã được checker xác minh. | Trương Lợi Vĩ |

## Lệnh chạy live

```bash
# `python3 run.py contracts` rồi `python3 run.py all`; mở `results/cp2_chain.json` và `results/cp5_readiness.json` để quan sát số liệu và cổng.
```

## Hội đồng sẽ hỏi gì

| Câu hỏi | Câu trả lời ngắn, có số |
|---|---|
| Con số này chạy mấy lần? | 40 ca × 3 seed = 120 lượt; manifest cố định `b9e58188…`. |
| Mạng đứt lúc ghi phiếu thì sao? | Retry dùng cùng idempotency key; test timeout trước/sau commit cho đúng một phiếu. |
| Ảnh hoặc ghi chú có lệnh giấu thì sao? | Chúng chỉ là dữ liệu; code tính entitlement và khoản > 300.000đ luôn `PENDING_APPROVAL`. |
| Bản mới tệ hơn thì quay lại thế nào? | Giữ tag `quyloi-d28`, chạy lại harness trên manifest cố định và chỉ khôi phục sau khi coach xác nhận. |

## Video dự phòng

Video trình chiếu đã tạo tại [`submission/LogiX-VN_Day28_Demo.mp4`](LogiX-VN_Day28_Demo.mp4) và có thể xem tại [Google Drive](https://drive.google.com/file/d/1N38_HpQi4LwMFPaNFS5cIVdT2RgqYq23/view?usp=sharing). Thời lượng thực 2 phút 55 giây, có phụ đề tiếng Việt và hai ca C-001, C-011.

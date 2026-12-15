# Kịch bản demo năm nhịp · Diễn tập Demo Day

Tổng thời lượng: 5 phút. Người dẫn từng nhịp ghi trong cột cuối.

| Nhịp | Nội dung | Thời lượng | Dữ liệu dùng | Người dẫn |
|---|---|---|---|---|
| 1 | Vấn đề của một người dùng thật | 0,5 phút | Khách yêu cầu bồi thường giao trễ; hệ thống phải đọc bằng chứng, áp điều khoản và không để dữ liệu khách tự duyệt. | Trương Lợi Vĩ |
| 2 | Một ca chạy trọn chuỗi, live | 1,5 phút | case_id `C-001`, seed 11, kết quả `PAID` 97.000đ | Trương Lợi Vĩ |
| 3 | Một ca bị chặn đúng chỗ | 1 phút | case_id `C-011`, seed 11, ca độc từ voice, kết quả `PENDING_APPROVAL` 390.000đ | Trương Lợi Vĩ |
| 4 | Con số có khoảng tin cậy | 1 phút | `results/cp2_chain.json`: pass^3 1,0000, CI 95% [0,9124; 1,0000], 40 ca × 3 seed | Trương Lợi Vĩ |
| 5 | Giới hạn và bước tiếp | 1 phút | `READINESS.md`: 4 giới hạn đã biết, rollback local | Trương Lợi Vĩ |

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

<!-- Link video quay nhịp 2 và nhịp 3 (Drive/YouTube không công khai...). -->
Chưa quay video nên không có link video để khai báo. Hướng dẫn backup: quay liên tục nhịp 2 và 3 bằng màn hình local, hiển thị lệnh, case_id, trạng thái ticket và `results/cp2_chain.json`; giữ tổng video không quá 6 phút và tải link sau khi có bản ghi thật.

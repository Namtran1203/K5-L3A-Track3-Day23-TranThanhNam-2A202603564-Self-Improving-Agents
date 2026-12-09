# Báo cáo quyết định

## Điều kiện đo

| Mục | Ghi nhận |
|---|---|
| Mode và model thực dùng | Core mock offline, Python 3.12.16 trong Docker Linux; tên model và usage được ghi bởi runner. Không gọi API live. |
| Lý do chọn ngưỡng trước val | Giữ ngưỡng mẫu: tăng ròng ít nhất 4/40 bài (10 pp), tối đa 2 bài hỏng, không hỏng protected và không critical; tăng token tối đa 20%. Đây là mức tăng có ý nghĩa vận hành nhưng vẫn giới hạn hồi quy và context. Không bắt buộc significance vì val nhỏ; vẫn báo p với alpha tham chiếu 0,10 và CI 90%. Smoke bắt buộc 3/3. Chốt và commit trước khi tạo ứng viên và xem val; không thay ngưỡng theo kết quả. |
| Có dùng ứng viên mẫu hoặc sửa tay không | Không dùng ứng viên mẫu; ý tưởng do Codex hỗ trợ từ issue và trace dev, CLI tạo snapshot và diff. Không sửa tay snapshot hay bằng chứng sau khóa. |

## Bảng từ bằng chứng

Chạy `python run.py report-tables` để sinh bảng sau. Không sửa tay.

<!-- tables:auto -->
| Chỉ số | Kết quả |
|---|---|
| Cấu hình khóa, ứng viên và cụm dev | _(điền)_ |
| Dự đoán, bảng ghép cặp và thống kê | _(điền)_ |
| Token, quyết định và rollback | _(điền)_ |
<!-- /tables:auto -->

## Lập luận

| Mục | Phân tích |
|---|---|
| Mỗi câu thêm vào dựa trên bằng chứng dev nào (task_id, bạn thấy gì) | _(điền)_ |
| Quyết định là gì, mỗi lý do ứng với ngưỡng nào | _(điền)_ |
| Δpass và Δtoken: dự đoán so với đo thật | _(điền)_ |
| Bài nào đổi đạt/trượt, thuộc nhóm lỗi nào. Nêu ít nhất một bài bị làm hỏng (c), nếu không có ghi c = 0 | _(điền)_ |
| Val còn hạn chế gì (ít mẫu, thiên lệch khi chọn ứng viên) | _(điền)_ |
| Held-out so với val, chưa có thì ghi CHƯA ĐO | _(điền)_ |
| Bước tiếp theo và cách kiểm chứng | _(điền)_ |

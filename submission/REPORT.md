# Báo cáo quyết định

## Điều kiện đo

| Mục | Ghi nhận |
|---|---|
| Mode và model thực dùng | Core mock offline, model `qwen/qwen3-coder-30b-a3b-instruct`, Python 3.12.16 trong Docker Linux. Không gọi API live. |
| Lý do chọn ngưỡng trước val | Giữ ngưỡng mẫu: tăng ròng ít nhất 4/40 bài (10 pp), tối đa 2 bài hỏng, không hỏng protected và không critical; tăng token tối đa 20%. Đây là mức tăng có ý nghĩa vận hành nhưng vẫn giới hạn hồi quy và context. Không bắt buộc significance vì val nhỏ; vẫn báo p với alpha tham chiếu 0,10 và CI 90%. Smoke bắt buộc 3/3. Chốt và commit trước khi tạo ứng viên và xem val; không thay ngưỡng theo kết quả. |
| Có dùng ứng viên mẫu hoặc sửa tay không | Không dùng ứng viên mẫu; ý tưởng do Codex hỗ trợ từ issue và trace dev, CLI tạo snapshot và diff. Không sửa tay snapshot hay bằng chứng sau khóa. |

## Bảng từ bằng chứng

Chạy `python run.py report-tables` để sinh bảng sau. Không sửa tay.

<!-- tables:auto -->
| Chỉ số | Kết quả |
|---|---|
| Ứng viên | v1 |
| Tệp thay đổi | system_prompt.md |
| SHA-256 cấu hình v0 | 964ede15b100d6215f1234a16d2165c93deacaf6119de153417ed8f2e63e973c |
| SHA-256 cấu hình ứng viên | a44733be2a0b29e13e6cb66b384d03af4af01ac4045d92577564877861683c40 |
| Cụm dev | chunk:edge_empty (3), dedupe:edge_order (3), moving_average:edge_window (3) |
| Dự đoán Δpass | 10 pp |
| Dự đoán Δtoken | 10 % |
| Cùng đạt / cải thiện b / hồi quy c / cùng trượt | 18 / 7 / 2 / 13 |
| Hồi quy protected | 1 |
| Δpass | 12,50 pp |
| McNemar exact p | 0,1797 |
| Khoảng tin cậy 90 % | 0,00 đến 25,00 pp |
| Δtoken | 16,90 % |
| Quyết định | REJECT |
| Rollback | v0, smoke 3/3 |
<!-- /tables:auto -->

## Lập luận

| Mục | Phân tích |
|---|---|
| Mỗi câu thêm vào dựa trên bằng chứng dev nào (task_id, bạn thấy gì) | `dev-chunk-50ce085b3a`, `dev-chunk-5a0b7d48d0`, `dev-chunk-f227677edf` đều qua visible nhưng trượt `edge_empty`; issue yêu cầu từ chối input rỗng/kích thước không dương và giữ batch cuối. `dev-dedupe-0ca8583033`, `dev-dedupe-8b4a15e2ea`, `dev-dedupe-d3da4beb4a` trượt `edge_order`; issue nêu thứ tự lần gặp đầu, phần tử dạng list, reverse và sentinel. `dev-moving-average-67f4d2b7bd`, `dev-moving-average-e03ee8f35c`, `dev-moving-average-fb26dc304b` trượt `edge_window`; issue yêu cầu từ chối window không dương hoặc dài hơn input, kể cả input rỗng. Các câu trong prompt tóm tắt đúng những hợp đồng này. |
| Quyết định là gì, mỗi lý do ứng với ngưỡng nào | REJECT: `c_protected=1` vượt `max_protected_broken=0`. Các điều kiện khác đạt: `b-c=5 ≥ 4`, `c=2 ≤ 2`, `critical=0`, Δtoken `16,90% ≤ 20%`. Ý nghĩa p=0,1797 và CI 90% [0,00; 25,00] pp vẫn được báo cáo; significance không bật. |
| Δpass và Δtoken: dự đoán so với đo thật | Dự đoán +10 pp và +10%; đo được Δpass +12,50 pp, Δtoken +16,90%. Chiều cải thiện được dự đoán đúng, độ lớn tăng pass thấp hơn thực tế 2,50 pp; token tăng cao hơn dự đoán 6,90 điểm %. |
| Bài nào đổi đạt/trượt, thuộc nhóm lỗi nào. Nêu ít nhất một bài bị làm hỏng (c), nếu không có ghi c = 0 | Có 7 bài cải thiện (b): `val-chunk-0cb759c88b`, `val-chunk-3877a78313` (chunk); `val-merge-config-ab1d9cd77f` (merge_config); `val-normalize-name-9e8f1ddaab` (normalize_name); `val-paginate-2f5a39369a` (paginate); `val-parse-ts-8ddd7cdd5c` (parse_ts); `val-round-money-a9c0827bec` (round_money). Có 2 hồi quy (c): `val-merge-config-47b56aaf6e` (merge_config, protected) và `val-parse-ts-dec8951ad8` (parse_ts). Vì hồi quy protected không được phép, không phát hành dù mức tăng ròng tốt. |
| Val còn hạn chế gì (ít mẫu, thiên lệch khi chọn ứng viên) | Val có 40 cặp và chỉ một ứng viên, nên ước lượng còn nhiễu; CI 90% từ 0 đến 25 pp bao gồm mức tăng bằng 0. Việc viết một ứng viên sau khi đọc dev là lựa chọn có chủ đích, nhưng nếu tiếp tục thử/sửa dựa vào val rồi chọn kết quả tốt nhất thì val sẽ thành dữ liệu chọn mô hình và không còn độc lập. |
| Held-out so với val, chưa có thì ghi CHƯA ĐO | CHƯA ĐO. Freeze giữ `ACTIVE=v0`; held-out do giảng viên chạy sau freeze trên v0 và ứng viên đã khóa. |
| Bước tiếp theo và cách kiểm chứng | Giữ v0. Tạo một ứng viên mới trong workspace/bản sao riêng, tập trung loại hồi quy ngoài nhóm mục tiêu; đăng ký trước ngưỡng và không dùng lại val hiện tại để chọn giữa nhiều ứng viên. Nhờ người chấm đo held-out trên v0 và ứng viên đã khóa rồi so với val. |

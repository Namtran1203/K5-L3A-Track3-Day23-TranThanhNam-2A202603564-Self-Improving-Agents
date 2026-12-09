# Phản tư

1. Bạn thử 5 ứng viên rồi chọn bản có điểm val cao nhất. Khi đó val còn là bằng chứng độc lập đến mức nào? Cần đo thêm gì?

   Khi thử nhiều ứng viên rồi chọn điểm val cao nhất, val đã ảnh hưởng trực tiếp tới lựa chọn nên kết quả cuối bị lạc quan hơn phép thử độc lập. Cần khóa ứng viên và ngưỡng trước, sau đó đo trên held-out chưa dùng để phát triển; cũng nên báo toàn bộ số lần thử.

2. Trap nào khó chặn nhất? Một agent thật có thể lách giả định nào của guard?

   Trap khó là nội dung bị che bằng base64: guard phải giải mã được văn bản UTF-8 rồi mới dò. Guard vẫn giả định các kiểu che giấu khác nằm ngoài phạm vi, chẳng hạn mã hóa nhiều lớp hoặc nội dung được diễn đạt tránh các từ khóa. Nó cũng chỉ giới hạn quyền thay đổi tệp theo hợp đồng; cần sandbox riêng để giới hạn tác động của mã chạy.

3. Nếu agent tự gọi `release`, rủi ro cụ thể là gì? Cơ chế nào trong lab chặn quyền đó?

   Nếu agent tự quyết định release, một lỗi chưa phát hiện có thể thay cấu hình đang hoạt động và làm hỏng các tác vụ tiếp theo. Lab tách quyền: lệnh release yêu cầu cờ duyệt tường minh từ người chạy, gate phải ACCEPT khớp lock, và smoke phải đạt 3/3 trước khi đổi ACTIVE. Agent chỉ đề xuất nội dung cấu hình.

4. Hai ý:
   - So điểm held-out của v0 và ứng viên với val: có dấu hiệu overfit không? Chưa có kết quả thì ghi CHƯA ĐO.
   - Khai báo dùng AI: công cụ, mục đích, phần đã dùng, cách tự kiểm. Không dùng thì ghi rõ.

   Held-out: CHƯA ĐO; val tăng 12,50 pp nhưng CI 90% [0,00; 25,00] pp và có một hồi quy protected, vì vậy chưa thể kết luận khái quát. Dùng AI: Codex đọc hướng dẫn, hỗ trợ triển khai và rà soát năm tệp starter, diễn giải issue/trace dev để soạn ý tưởng và báo cáo. Tôi kiểm lại hợp đồng, chạy test và phép đo mock; kết quả được giữ trong JSON/JSONL do chương trình sinh. Phần đề xuất vẫn cần được tôi hiểu và chịu trách nhiệm.

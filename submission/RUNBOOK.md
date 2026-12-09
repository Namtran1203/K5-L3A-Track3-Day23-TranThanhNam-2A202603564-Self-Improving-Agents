# Chạy lại bài lab trên máy này

Core sử dụng mock, không cần API key, không phát sinh phí model. Năm tệp triển khai nằm trong `starter/`. Các tệp đóng băng được giữ nguyên.

## Môi trường đã kiểm chứng

- Windows có Python 3.12.10, môi trường `.venv`, cài bằng `pip install --require-hashes -r requirements.lock`.
- Kết quả core được đo trong Docker Linux với Python 3.12.16, pytest 8.4.2. Container làm việc tại `/lab`, mount trực tiếp repo.
- Trên Windows, `tools/gen_tasks.py` dùng xuống dòng mặc định CRLF khi sinh lại dữ liệu; chỉ mục gốc dùng LF nên preflight không đạt. Ngoài ra thư mục `%TEMP%/pytest-of-thanh` hiện bị chặn quyền. Chạy core trong Linux giải quyết hai vấn đề này mà không sửa hạ tầng đóng băng.

## Dùng container hiện có

Mở Docker Desktop, chạy PowerShell tại gốc repo:

```powershell
docker start t3d23-core
docker exec t3d23-core python run.py preflight
docker exec t3d23-core python run.py test --include-todo
docker exec t3d23-core python run.py submit-check
docker exec t3d23-core python evaluate.py
```

`test --include-todo` có test toàn vòng chạy trên bản sao tạm, không thay ứng viên đã khóa. Đánh giá và test có thể mất vài phút khi repo mount từ Windows.

## Tạo lại môi trường Linux

```powershell
docker run -d --name t3d23-core -v "${PWD}:/lab" -w /lab python:3.12.16-slim sleep infinity
docker exec t3d23-core sh -c 'apt-get update -qq && apt-get install -y -qq git'
docker exec t3d23-core git config --global --add safe.directory /lab
docker exec t3d23-core python -m pip install --require-hashes -r requirements.lock
```

Nếu tên container đã tồn tại, dùng `docker start t3d23-core`. Dừng sau khi dùng bằng `docker stop t3d23-core`.

## Giữ bằng chứng đã khóa

Không chạy lại `val --version v0` trên workspace nộp bài vì sẽ ghi đè một nhánh của phép đo ghép cặp. Thử ứng viên khác hoặc đo live trong bản sao riêng. Báo cáo và cache được sinh từ lệnh CLI; không sửa trace, ledger hoặc gate bằng tay.

Repo đã có remote GitHub. Sau khi rà soát báo cáo và khai báo AI, có thể push bằng `git push origin HEAD`, rồi nộp URL repo cùng SHA từ `git rev-parse HEAD` theo hướng dẫn của giảng viên.

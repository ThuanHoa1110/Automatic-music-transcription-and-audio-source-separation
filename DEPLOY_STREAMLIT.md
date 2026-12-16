# Deploy demo Streamlit riêng

Ứng dụng dùng Streamlit Community Cloud. Cloud lấy mã từ GitHub rồi cấp một địa chỉ riêng dạng `*.streamlit.app`; URL chỉ được cấp sau khi deploy trong tài khoản Streamlit.

## Cấu hình đã có trong dự án

- Entrypoint: `app.py` ở thư mục gốc.
- Dependencies: `requirements.txt` ở thư mục gốc.
- Giao diện: `.streamlit/config.toml`.
- Không cần API key hay tệp secrets.
- Nếu không có WAV mẫu trong repo, ứng dụng có nút **Tạo bộ dữ liệu mẫu**. Lần đầu nút này tải các ví dụ từ librosa và tạo hỗn hợp mô phỏng trên máy chạy app. Có thể cần vài phút; nếu máy chủ bị khởi động lại và mất tệp tạm, có thể tạo lại từ nút này.

## Triển khai

1. Đẩy mã triển khai lên một nhánh GitHub, ví dụ `streamlit-demo`. Không đưa `venv/`, file secrets, hoặc tệp WAV đã tải lên riêng tư vào repository.
2. Đăng nhập [Streamlit Community Cloud](https://share.streamlit.io/) bằng GitHub và cấp quyền cho repository cần triển khai. Cần quyền admin trên repo để kết nối/deploy.
3. Chọn **Create app** rồi nhập repository, branch `streamlit-demo`, và entrypoint `app.py`.
4. Trong **Advanced settings**, chọn Python 3.12. Có thể đặt custom subdomain như `audio-amt-demo` nếu tên đó còn trống.
5. Deploy; chờ Streamlit cài dependencies và khởi động ứng dụng. Khi trạng thái app là running, lấy URL được hiển thị, dạng `https://<subdomain>.streamlit.app`.
6. Mở URL ở cửa sổ riêng tư để kiểm tra lượt xem công khai. Chọn **Tạo bộ dữ liệu mẫu**, đợi tải xong, rồi thử từng tab; không cần tải dữ liệu riêng lên GitHub.

Nếu repo là private, cần cấp quyền truy cập private repo cho Streamlit. Nếu muốn bất kỳ ai mở được link mà không đăng nhập, đặt app ở chế độ public trong phần Sharing. Repo public đồng nghĩa mã nguồn và các tệp đã commit cũng có thể được xem công khai.

## Lưu ý với dữ liệu mẫu

Các clip nguồn đến từ bộ ví dụ của librosa, có thông tin tác giả và giấy phép theo từng bản ghi. Demo có liên kết tới [trang ghi âm mẫu của librosa](https://librosa.org/doc/latest/recordings.html). Các hỗn hợp ICA/NMF là dữ liệu mô phỏng được tạo từ những clip này; không phải bản thu đồng thời bằng nhiều micro.

## Tình trạng hiện tại

Tệp này mô tả quy trình; nó không tự đăng nhập hoặc xuất bản ứng dụng. Cần kết nối GitHub trong Streamlit Community Cloud để cấp URL. Sau khi deploy xong, URL thật có thể được thêm vào README.

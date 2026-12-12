# Thành viên 5 – Web App tra cứu URL an toàn

Người thực hiện: Đặng Thị Thu Hương – 2351160527  
Vai trò: Web App Developer & System Integrator  
Thời hạn: 8h ngày 30/11/2026

## Chức năng

- Giao diện nhập chuỗi URL nghi ngờ bằng Streamlit.
- Kết hợp rule-based danh sách đen/trắng với mô hình ML của Thành viên 3.
- Hiển thị điểm nghi ngờ, mức độ, bằng chứng lexical và khuyến cáo kiểm tra bổ sung.
- Hiển thị URL đã che (`hxxp`/`hxxps`, dấu `.` thành `[.]`) để không thể bấm trực tiếp.
- Tích hợp Dashboard BI của Thành viên 4 trong cùng ứng dụng.
- Cấm truy cập HTTP, DNS, socket hoặc URL đích trong toàn bộ luồng tra cứu.

## Cài đặt

Chạy từ thư mục `src/`:

```powershell
python -m pip install -r web_app/requirements.txt
python -m pip install -r ml_url/requirements.txt
streamlit run web_app/app.py
```

Ứng dụng chạy tại địa chỉ do Streamlit cung cấp, thường là `http://localhost:8501`.
Địa chỉ này là địa chỉ máy chủ ứng dụng; dữ liệu URL người dùng không được gửi ra ngoài.

## Cách sử dụng

1. Chọn **Tra cứu URL**.
2. Nhập URL đã che hoặc URL thuần, ví dụ:
   `hxxps://vietcombank-xacminh[.]top/login`
3. Chọn **Phân tích offline**.
4. Xem luật danh sách, mức nghi ngờ ML và bằng chứng kỹ thuật.
5. Chọn **Dashboard BI** để xem các trang phân tích của Thành viên 4.

## Tích hợp mô hình

Ứng dụng import hàm `check_url()` từ `ml_url/predict.py`. Hàm này:

- đọc mô hình `models/url_phishing_model.pkl`;
- trích xuất 33 đặc trưng lexical;
- không gửi HTTP request hoặc phân giải DNS;
- trả kết quả không khẳng định 100% URL là an toàn hay lừa đảo.

## Kiểm thử an toàn

Chạy:

```powershell
cd src
python web_app/test_network_safety.py
```

Bài kiểm thử chặn `socket.socket`, `socket.create_connection`, `socket.getaddrinfo`
và quét AST để phát hiện import mạng trong ba file tra cứu URL.

## Cấu trúc bàn giao

```text
src/web_app/
├── app.py
├── requirements.txt
├── README.md
├── test_network_safety.py
└── NETWORK_SAFETY_AUDIT.md
```

Xem nhật ký kiểm thử chi tiết tại `NETWORK_SAFETY_AUDIT.md`.

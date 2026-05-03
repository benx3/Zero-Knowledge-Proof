# Demo ứng dụng Zero-Knowledge Proof (ZKP) bằng Streamlit

## Giới thiệu
Dự án này mô phỏng ứng dụng Zero-Knowledge Proof cho 2 bài toán:

1. Xác thực danh tính đủ 18 tuổi mà không công khai dữ liệu cá nhân.
2. Chứng minh giao dịch chuyển khoản hợp lệ mà không công khai số dư tài khoản.

Lưu ý quan trọng:
Đây là demo học thuật mô phỏng bằng hash commitment (SHA-256 + salt), **không phải** hệ ZKP thật như zk-SNARK/zk-STARK.

## Chức năng chính

### 1) Xác thực danh tính không tiết lộ thông tin
- Input: Họ tên, ngày sinh, số CCCD giả lập.
- Hệ thống chỉ kết luận:
  - "Người dùng đủ 18 tuổi"
  - hoặc "Không đủ điều kiện"
- Không hiển thị ngày sinh thật và số CCCD thật ở phần kết quả.
- Proof được mô phỏng bằng hash SHA-256 từ dữ liệu riêng tư + salt.
- Có luồng hiển thị từng bước xử lý login/eKYC trên UI:
  - thu nhận dữ liệu đã che (masked)
  - kiểm tra input
  - chuẩn hóa dữ liệu + thêm salt
  - sinh proof hash
  - verifier xác nhận và trả kết luận
- Có animation real-time (progress bar) để người xem theo dõi pipeline xử lý theo từng bước.

### 2) Chuyển khoản không tiết lộ thông tin
- Input: Số dư tài khoản, số tiền muốn chuyển, người nhận.
- Hệ thống chỉ chứng minh điều kiện `số dư >= số tiền chuyển`.
- Không hiển thị số dư thật ra màn hình kết quả.
- Chỉ hiển thị:
  - "Giao dịch hợp lệ"
  - hoặc "Giao dịch không hợp lệ"
- Có luồng hiển thị từng bước xử lý theo thời gian thực (progress bar):
  - thu nhận input đã che (masked)
  - kiểm tra input
  - chuẩn hóa dữ liệu + thêm salt
  - sinh proof hash
  - verifier xác nhận và trả trạng thái
- Có lịch sử giao dịch chỉ lưu:
  - mã giao dịch
  - người nhận
  - trạng thái
  - proof hash rút gọn
  - thời gian
- Có lịch sử log chi tiết từng bước giao dịch để xem lại trực tiếp trên web.

## Sơ đồ luồng (text flow)

```text
Prover -> Generate Proof -> Verifier -> Result
```

## Khác nhau giữa demo hash-based proof và ZKP thật

### Demo hiện tại (hash commitment)
- Dễ hiểu, dễ triển khai, phù hợp mục tiêu học thuật.
- Chỉ mô phỏng ý tưởng "chứng minh mà hạn chế lộ dữ liệu".
- Verifier trong demo có thể cần truy cập dữ liệu private đầu vào để kiểm tra lại hash.
- Không có các đảm bảo mật mã đầy đủ như tính soundness/zero-knowledge ở mức giao thức ZKP chuẩn.

### ZKP thật (zk-SNARK/zk-STARK)
- Dựa trên giao thức mật mã chuyên biệt và mạch tính toán (circuit/arithmetic constraints).
- Verifier xác minh proof nhỏ gọn mà không cần dữ liệu bí mật đầu vào.
- Có tính chất bảo mật và hiệu năng được nghiên cứu chặt chẽ.
- Triển khai phức tạp hơn, cần thư viện/hạ tầng chuyên dụng.

## Cấu trúc thư mục

```text
.
├─ app.py
├─ requirements.txt
├─ README.md
└─ utils/
   ├─ zkp_mock.py
   └─ validators.py
```

## Hướng dẫn chạy

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Ghi chú bảo mật
- Không lưu dữ liệu nhạy cảm vào lịch sử giao dịch.
- Demo này không dùng cho production, chỉ để học và trình diễn ý tưởng.

"""Các hàm kiểm tra dữ liệu đầu vào cho demo Streamlit."""

from __future__ import annotations

from datetime import date


def validate_identity_input(full_name: str, birth_date: date, cccd: str) -> list[str]:
    """Kiểm tra dữ liệu đầu vào của chức năng xác thực danh tính."""
    errors: list[str] = []

    if not full_name.strip():
        errors.append("Họ tên không được để trống.")

    if birth_date > date.today():
        errors.append("Ngày sinh không hợp lệ (lớn hơn ngày hiện tại).")

    cccd_clean = cccd.strip()
    if not cccd_clean:
        errors.append("Số CCCD giả lập không được để trống.")
    elif not cccd_clean.isdigit() or len(cccd_clean) not in (9, 12):
        errors.append("Số CCCD giả lập phải là 9 hoặc 12 chữ số.")

    return errors


def validate_transfer_input(balance: float, amount: float, recipient: str) -> list[str]:
    """Kiểm tra dữ liệu đầu vào của chức năng chuyển khoản bảo mật."""
    errors: list[str] = []

    if balance < 0:
        errors.append("Số dư không thể âm.")

    if amount <= 0:
        errors.append("Số tiền chuyển phải lớn hơn 0.")

    if not recipient.strip():
        errors.append("Người nhận không được để trống.")

    return errors

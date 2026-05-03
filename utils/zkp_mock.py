"""Các hàm mô phỏng Zero-Knowledge Proof bằng hash commitment (SHA-256)."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime
import hashlib
import secrets


@dataclass
class IdentityProofPackage:
    """Gói dữ liệu proof cho xác thực danh tính."""

    proof_hash: str
    salt: str
    public_claim: str


@dataclass
class TransferProofPackage:
    """Gói dữ liệu proof cho giao dịch chuyển khoản."""

    tx_id: str
    recipient: str
    proof_hash: str
    salt: str
    status: str
    created_at: str


def sha256_hex(raw_text: str) -> str:
    """Băm chuỗi đầu vào bằng SHA-256 và trả về hex digest."""
    return hashlib.sha256(raw_text.encode("utf-8")).hexdigest()


def is_adult(birth_date: date, min_age: int = 18) -> bool:
    """Kiểm tra người dùng có đủ tuổi tối thiểu hay không."""
    today = date.today()
    age = today.year - birth_date.year
    if (today.month, today.day) < (birth_date.month, birth_date.day):
        age -= 1
    return age >= min_age


def generate_identity_proof(full_name: str, birth_date: date, cccd: str) -> tuple[IdentityProofPackage, bool]:
    """Sinh proof danh tính từ dữ liệu riêng tư + salt ngẫu nhiên."""
    adult_flag = is_adult(birth_date)
    salt = secrets.token_hex(16)

    # Dữ liệu riêng tư được gắn kèm cờ tuổi để tạo hash commitment.
    private_payload = f"{full_name}|{birth_date.isoformat()}|{cccd}|adult={adult_flag}|{salt}"
    proof_hash = sha256_hex(private_payload)

    claim = "Nguoi dung du 18 tuoi" if adult_flag else "Nguoi dung chua du 18 tuoi"
    package = IdentityProofPackage(
        proof_hash=proof_hash,
        salt=salt,
        public_claim=claim,
    )
    return package, adult_flag


def verify_identity_proof(
    proof: IdentityProofPackage,
    full_name: str,
    birth_date: date,
    cccd: str,
    expected_adult_flag: bool,
) -> bool:
    """Verifier kiểm tra proof có khớp với dữ liệu bí mật đã cam kết hay không."""
    private_payload = (
        f"{full_name}|{birth_date.isoformat()}|{cccd}|adult={expected_adult_flag}|{proof.salt}"
    )
    return sha256_hex(private_payload) == proof.proof_hash


def generate_transfer_proof(balance: float, amount: float, recipient: str) -> tuple[TransferProofPackage, bool]:
    """Sinh proof cho điều kiện so dư >= so tien chuyen, không công bố số dư."""
    is_valid = balance >= amount
    salt = secrets.token_hex(16)
    tx_id = secrets.token_hex(6).upper()
    created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # Hash commitment dùng dữ liệu nhạy cảm nhưng chỉ công bố hash.
    private_payload = f"{balance:.2f}|{amount:.2f}|{recipient}|valid={is_valid}|{salt}"
    proof_hash = sha256_hex(private_payload)

    package = TransferProofPackage(
        tx_id=tx_id,
        recipient=recipient,
        proof_hash=proof_hash,
        salt=salt,
        status="Giao dich hop le" if is_valid else "Giao dich khong hop le",
        created_at=created_at,
    )
    return package, is_valid


def verify_transfer_proof(
    proof: TransferProofPackage,
    balance: float,
    amount: float,
    recipient: str,
    expected_validity: bool,
) -> bool:
    """Verifier xác minh proof giao dịch mà không hiển thị số dư cho kết quả công khai."""
    private_payload = f"{balance:.2f}|{amount:.2f}|{recipient}|valid={expected_validity}|{proof.salt}"
    return sha256_hex(private_payload) == proof.proof_hash


def short_hash(full_hash: str, head: int = 10, tail: int = 6) -> str:
    """Rút gọn hash để hiển thị ngắn gọn trên UI."""
    if len(full_hash) <= head + tail:
        return full_hash
    return f"{full_hash[:head]}...{full_hash[-tail:]}"

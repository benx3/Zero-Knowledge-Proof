"""Demo Streamlit: Mô phỏng Zero-Knowledge Proof cho xác thực danh tính và chuyển khoản."""

from __future__ import annotations

from datetime import date, datetime
import time

import pandas as pd
import streamlit as st

from utils.validators import validate_identity_input, validate_transfer_input
from utils.zkp_mock import (
    generate_identity_proof,
    generate_transfer_proof,
    short_hash,
    verify_identity_proof,
    verify_transfer_proof,
)

st.set_page_config(
    page_title="ZKP Demo App",
    page_icon="🔐",
    layout="wide",
)

# CSS đơn giản để tăng tính trực quan cho giao diện.
st.markdown(
    """
    <style>
      @import url('https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;600;700;800&family=JetBrains+Mono:wght@400;600&display=swap');

      :root {
        --bg: #f7f4ed;
        --card: #fffaf0;
        --ink: #1d1e20;
        --primary: #0d6e6e;
        --accent: #f4a261;
        --line: #d7d2c4;
      }

      .stApp {
        background:
          radial-gradient(1200px 600px at 0% 0%, #f9e7cc 0, transparent 60%),
          radial-gradient(1200px 600px at 100% 100%, #d7ece7 0, transparent 55%),
          var(--bg);
        color: var(--ink);
      }

      html, body, [class*="css"] {
        font-family: 'Be Vietnam Pro', sans-serif;
      }

      .hero-card {
        border: 1px solid var(--line);
        background: var(--card);
        border-radius: 16px;
        padding: 1rem 1.25rem;
        box-shadow: 0 10px 24px rgba(0, 0, 0, 0.06);
      }

      .mono {
        font-family: 'JetBrains Mono', monospace;
      }
    </style>
    """,
    unsafe_allow_html=True,
)


if "tx_history" not in st.session_state:
    st.session_state.tx_history = []

if "identity_log_history" not in st.session_state:
    st.session_state.identity_log_history = []

if "transfer_log_history" not in st.session_state:
    st.session_state.transfer_log_history = []


def mask_value(raw_value: str, keep_start: int = 2, keep_end: int = 2) -> str:
    """Che bớt dữ liệu nhạy cảm trước khi hiển thị trên UI."""
    value = raw_value.strip()
    if not value:
        return "(trong)"
    if len(value) <= keep_start + keep_end:
        return "*" * len(value)
    return f"{value[:keep_start]}{'*' * (len(value) - keep_start - keep_end)}{value[-keep_end:]}"


def render_login_pipeline_demo(
    full_name: str,
    cccd: str,
    proof_hash: str,
    is_valid: bool,
    adult_flag: bool,
) -> list[dict[str, str]]:
    """Hiển thị pipeline login theo thời gian thực để người dùng quan sát từng bước bảo mật."""
    st.markdown("### 🔄 Luồng login bảo mật theo từng bước (real-time)")
    progress_bar = st.progress(0, text="Khởi tạo pipeline...")
    step_box = st.empty()
    detail_box = st.empty()
    log_steps: list[dict[str, str]] = []

    steps = [
        "Bước 1 - Thu nhận dữ liệu từ client ở dạng bảo vệ",
        "Bước 2 - Kiểm tra hợp lệ đầu vào",
        "Bước 3 - Chuẩn hóa dữ liệu và thêm salt ngẫu nhiên",
        "Bước 4 - Sinh hash commitment SHA-256",
        "Bước 5 - Verifier kiểm tra proof và kết luận",
    ]

    step_delay = 0.35
    for index, step_text in enumerate(steps, start=1):
        progress_pct = int((index / len(steps)) * 100)
        progress_bar.progress(progress_pct, text=f"{step_text}...")
        step_box.info(step_text)
        detail_text = ""

        if index == 1:
            masked_payload = {
                "ho_ten_masked": mask_value(full_name, keep_start=1, keep_end=1),
                "ngay_sinh_masked": "**/**/****",
                "cccd_masked": mask_value(cccd, keep_start=0, keep_end=3),
            }
            detail_box.json(masked_payload)
            detail_text = f"Input masked: {masked_payload}"
        elif index == 2:
            detail_text = "Input hợp lệ, đủ điều kiện để tạo proof."
            detail_box.success(detail_text)
        elif index == 3:
            detail_text = "payload = normalize(name, dob, cccd) + '|adult=' + flag + '|' + salt"
            detail_box.code(detail_text, language="text")
        elif index == 4:
            detail_text = f"proof = SHA256(payload) = {short_hash(proof_hash, 16, 10)}"
            detail_box.code(detail_text, language="text")
        else:
            if is_valid and adult_flag:
                detail_text = "Verifier: proof hợp lệ -> Người dùng đủ 18 tuổi"
                detail_box.success(detail_text)
            else:
                detail_text = "Verifier: proof không đạt điều kiện -> Không đủ điều kiện"
                detail_box.error(detail_text)

        log_steps.append(
            {
                "Bước": step_text,
                "Chi tiết": detail_text,
            }
        )

        time.sleep(step_delay)

    progress_bar.progress(100, text="Hoàn tất pipeline login bảo mật")
    return log_steps


def render_identity_log_history() -> None:
    """Hiển thị lịch sử log xác thực danh tính để xem lại các lần chạy trước."""
    st.markdown("### 🗂️ Lịch sử log xác thực danh tính")
    if not st.session_state.identity_log_history:
        st.info("Chưa có log xác thực danh tính.")
        return

    summary_rows = []
    for item in st.session_state.identity_log_history:
        summary_rows.append(
            {
                "Thời gian": item["Thời gian"],
                "Người dùng (masked)": item["Người dùng (masked)"],
                "Kết luận": item["Kết luận"],
                "Proof": item["Proof"],
            }
        )

    st.dataframe(pd.DataFrame(summary_rows), use_container_width=True, hide_index=True)

    for index, item in enumerate(reversed(st.session_state.identity_log_history), start=1):
        expander_title = f"Lần xác thực #{len(st.session_state.identity_log_history) - index + 1} - {item['Thời gian']}"
        with st.expander(expander_title):
            st.write(f"Người dùng (masked): {item['Người dùng (masked)']}")
            st.write(f"Kết luận: {item['Kết luận']}")
            st.write(f"Proof hash rút gọn: {item['Proof']}")
            st.markdown("Chi tiết từng bước:")
            st.dataframe(pd.DataFrame(item["Các bước"]), use_container_width=True, hide_index=True)


def mask_amount(value: float) -> str:
    """Che thông tin số tiền/số dư khi hiển thị log công khai."""
    raw_text = f"{value:,.0f}".replace(",", "")
    if len(raw_text) <= 2:
        return "**"
    return f"{raw_text[:1]}{'*' * (len(raw_text) - 2)}{raw_text[-1:]}"


def render_transfer_pipeline_demo(
    balance: float,
    amount: float,
    recipient: str,
    proof_hash: str,
    proof_ok: bool,
    is_transfer_valid: bool,
) -> list[dict[str, str]]:
    """Hiển thị pipeline chuyển khoản theo thời gian thực để người dùng thấy cơ chế bảo mật."""
    st.markdown("### 🔄 Luồng chuyển khoản bảo mật theo từng bước (real-time)")
    progress_bar = st.progress(0, text="Khởi tạo pipeline giao dịch...")
    step_box = st.empty()
    detail_box = st.empty()
    log_steps: list[dict[str, str]] = []

    steps = [
        "Bước 1 - Thu nhận lệnh giao dịch từ client ở dạng bảo vệ",
        "Bước 2 - Kiểm tra hợp lệ đầu vào",
        "Bước 3 - Chuẩn hóa payload và thêm salt ngẫu nhiên",
        "Bước 4 - Sinh proof hash SHA-256 cho điều kiện số dư",
        "Bước 5 - Verifier kiểm tra proof và trả trạng thái giao dịch",
    ]

    step_delay = 0.35
    for index, step_text in enumerate(steps, start=1):
        progress_pct = int((index / len(steps)) * 100)
        progress_bar.progress(progress_pct, text=f"{step_text}...")
        step_box.info(step_text)
        detail_text = ""

        if index == 1:
            masked_payload = {
                "so_du_masked": mask_amount(balance),
                "so_tien_chuyen_masked": mask_amount(amount),
                "nguoi_nhan": recipient.strip(),
            }
            detail_box.json(masked_payload)
            detail_text = f"Input masked: {masked_payload}"
        elif index == 2:
            detail_text = "Input hợp lệ, bắt đầu tạo proof giao dịch."
            detail_box.success(detail_text)
        elif index == 3:
            detail_text = "payload = normalize(balance, amount, recipient) + '|valid=' + flag + '|' + salt"
            detail_box.code(detail_text, language="text")
        elif index == 4:
            detail_text = f"proof = SHA256(payload) = {short_hash(proof_hash, 16, 10)}"
            detail_box.code(detail_text, language="text")
        else:
            if proof_ok and is_transfer_valid:
                detail_text = "Verifier: proof hợp lệ -> Giao dịch hợp lệ"
                detail_box.success(detail_text)
            else:
                detail_text = "Verifier: proof không đạt điều kiện -> Giao dịch không hợp lệ"
                detail_box.error(detail_text)

        log_steps.append({"Bước": step_text, "Chi tiết": detail_text})
        time.sleep(step_delay)

    progress_bar.progress(100, text="Hoàn tất pipeline chuyển khoản bảo mật")
    return log_steps


def render_transfer_log_history() -> None:
    """Hiển thị lịch sử log chuyển khoản để người dùng xem lại toàn bộ các lần chạy."""
    st.markdown("### 🗂️ Lịch sử log chuyển khoản bảo mật")
    if not st.session_state.transfer_log_history:
        st.info("Chưa có log chuyển khoản bảo mật.")
        return

    summary_rows = []
    for item in st.session_state.transfer_log_history:
        summary_rows.append(
            {
                "Thời gian": item["Thời gian"],
                "Người nhận": item["Người nhận"],
                "Trạng thái": item["Trạng thái"],
                "Proof": item["Proof"],
            }
        )

    st.dataframe(pd.DataFrame(summary_rows), use_container_width=True, hide_index=True)

    for index, item in enumerate(reversed(st.session_state.transfer_log_history), start=1):
        expander_title = f"Lần chuyển khoản #{len(st.session_state.transfer_log_history) - index + 1} - {item['Thời gian']}"
        with st.expander(expander_title):
            st.write(f"Người nhận: {item['Người nhận']}")
            st.write(f"Trạng thái: {item['Trạng thái']}")
            st.write(f"Proof hash rút gọn: {item['Proof']}")
            st.markdown("Chi tiết từng bước:")
            st.dataframe(pd.DataFrame(item["Các bước"]), use_container_width=True, hide_index=True)


def render_home() -> None:
    """Trang chủ giới thiệu mục tiêu và thành phần chính của demo."""
    st.title("🔐 Demo ứng dụng Zero-Knowledge Proof")
    st.subheader("Xác thực danh tính và chuyển khoản bảo mật (mô phỏng học thuật)")

    st.markdown(
        """
        <div class="hero-card">
          <h3>🎯 Mục tiêu demo</h3>
          <p>
            Mô phỏng cách Prover tạo <b>proof</b> để Verifier xác nhận điều kiện đúng,
            nhưng không công khai dữ liệu nhạy cảm.
          </p>
          <p>
            Lưu ý: Đây là <b>hash-based commitment demo</b>, không phải zk-SNARK/zk-STARK thật.
          </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("### ⚙️ Luồng tổng quát")
    st.code("Prover -> Generate Proof -> Verifier -> Result", language="text")

    st.info(
        "Sidebar bên trái cho phép chuyển giữa các trang: Trang chủ, Xác thực danh tính, "
        "Chuyển khoản bảo mật, và Giải thích kỹ thuật."
    )


def render_identity_verification() -> None:
    """Trang mô phỏng xác thực đủ 18 tuổi mà không lộ ngày sinh/CCCD ở kết quả."""
    st.title("🪪 Xác thực danh tính không tiết lộ thông tin")
    st.caption("Chỉ chứng minh điều kiện: người dùng đủ 18 tuổi.")

    with st.form("identity_form"):
        full_name = st.text_input("Họ tên")
        birth_date = st.date_input(
            "Ngày sinh",
            value=date(2000, 1, 1),
            max_value=date.today(),
            format="DD/MM/YYYY",
        )
        cccd = st.text_input("Số CCCD giả lập", type="password")
        submitted = st.form_submit_button("Tạo proof và xác minh", type="primary")

    if not submitted:
        render_identity_log_history()
        return

    errors = validate_identity_input(full_name, birth_date, cccd)
    if errors:
        for err in errors:
            st.error(err)
        render_identity_log_history()
        return

    proof_package, adult_flag = generate_identity_proof(full_name, birth_date, cccd)
    is_valid = verify_identity_proof(
        proof=proof_package,
        full_name=full_name,
        birth_date=birth_date,
        cccd=cccd,
        expected_adult_flag=adult_flag,
    )

    step_logs = render_login_pipeline_demo(
        full_name=full_name,
        cccd=cccd,
        proof_hash=proof_package.proof_hash,
        is_valid=is_valid,
        adult_flag=adult_flag,
    )

    st.session_state.identity_log_history.append(
        {
            "Thời gian": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "Người dùng (masked)": mask_value(full_name, keep_start=1, keep_end=1),
            "Kết luận": "Người dùng đủ 18 tuổi" if (is_valid and adult_flag) else "Không đủ điều kiện",
            "Proof": short_hash(proof_package.proof_hash),
            "Các bước": step_logs,
        }
    )

    st.markdown("### ✅ Kết luận từ Verifier")
    if is_valid and adult_flag:
        st.success("Người dùng đủ 18 tuổi")
    else:
        st.error("Không đủ điều kiện")

    st.markdown("### 🔎 Bằng chứng công khai (không chứa dữ liệu nhạy cảm)")
    st.write(f"Proof hash: `{proof_package.proof_hash}`")
    st.write(f"Public claim: **{proof_package.public_claim}**")

    st.warning(
        "Đây là mô phỏng ZKP bằng hash SHA-256 + salt. "
        "Ứng dụng không sử dụng zk-SNARK/zk-STARK thật."
    )

    render_identity_log_history()


def render_secure_transfer() -> None:
    """Trang mô phỏng chuyển khoản bảo mật, chỉ công bố tính hợp lệ giao dịch."""
    st.title("💸 Chuyển khoản không tiết lộ thông tin")
    st.caption("Chứng minh điều kiện: số dư >= số tiền chuyển.")

    with st.form("transfer_form"):
        balance = st.number_input("Số dư tài khoản", min_value=0.0, step=1000.0)
        amount = st.number_input("Số tiền muốn chuyển", min_value=0.0, step=1000.0)
        recipient = st.text_input("Người nhận")
        submitted = st.form_submit_button("Tạo proof giao dịch", type="primary")

    if not submitted:
        render_transfer_log_history()
    else:
        errors = validate_transfer_input(balance, amount, recipient)
        if errors:
            for err in errors:
                st.error(err)
            render_transfer_log_history()
        else:
            proof_package, is_transfer_valid = generate_transfer_proof(balance, amount, recipient)
            proof_ok = verify_transfer_proof(
                proof=proof_package,
                balance=balance,
                amount=amount,
                recipient=recipient,
                expected_validity=is_transfer_valid,
            )

            step_logs = render_transfer_pipeline_demo(
                balance=balance,
                amount=amount,
                recipient=recipient,
                proof_hash=proof_package.proof_hash,
                proof_ok=proof_ok,
                is_transfer_valid=is_transfer_valid,
            )

            st.markdown("### 🧾 Kết luận từ Verifier")
            if proof_ok and is_transfer_valid:
                st.success("Giao dịch hợp lệ")
                status = "Giao dịch hợp lệ"
            else:
                st.error("Giao dịch không hợp lệ")
                status = "Giao dịch không hợp lệ"

            # Lịch sử chỉ lưu metadata giao dịch, không lưu số dư/số tiền.
            st.session_state.tx_history.append(
                {
                    "Mã giao dịch": proof_package.tx_id,
                    "Người nhận": proof_package.recipient,
                    "Trạng thái": status,
                    "Proof hash rút gọn": short_hash(proof_package.proof_hash),
                    "Thời gian": proof_package.created_at,
                }
            )

            st.session_state.transfer_log_history.append(
                {
                    "Thời gian": proof_package.created_at,
                    "Người nhận": proof_package.recipient,
                    "Trạng thái": status,
                    "Proof": short_hash(proof_package.proof_hash),
                    "Các bước": step_logs,
                }
            )

    st.markdown("### 📜 Lịch sử giao dịch (không chứa dữ liệu nhạy cảm)")
    if st.session_state.tx_history:
        history_df = pd.DataFrame(st.session_state.tx_history)
        st.dataframe(history_df, use_container_width=True, hide_index=True)
    else:
        st.info("Chưa có giao dịch nào.")

    render_transfer_log_history()


def render_technical_explanation() -> None:
    """Giải thích kỹ thuật và giới hạn của bản demo."""
    st.title("🧠 Giải thích kỹ thuật")

    st.markdown("### 1) Mô hình trong demo")
    st.markdown(
        """
        - Prover lấy dữ liệu bí mật + salt để tạo hash SHA-256.
        - Verifier kiểm tra lại hash có khớp không và đưa ra kết luận điều kiện.
        - Dữ liệu nhạy cảm không được hiển thị ở phần kết quả công khai.
        """
    )

    st.markdown("### 2) Sơ đồ luồng")
    st.code(
        """
        Prover
          |
          v
        Generate Proof (SHA-256 + salt)
          |
          v
        Verifier
          |
          v
        Result
        """.strip(),
        language="text",
    )

    st.markdown("### 3) Vì sao không phải ZKP thật?")
    st.warning(
        "Bản demo này dùng hash commitment để minh họa ý tưởng không lộ dữ liệu, "
        "nhưng chưa có tính chất mật mã đầy đủ như hệ ZKP thật (zk-SNARK/zk-STARK)."
    )

    st.markdown("### 4) Điểm cần nhớ")
    st.markdown(
        """
        - Đây là demo học thuật để dễ hiểu luồng Prover/Verifier.
        - Không dùng cho production tài chính hoặc eKYC thật.
        """
    )


def main() -> None:
    """Điểm vào chính của ứng dụng Streamlit."""
    st.sidebar.title("📌 Điều hướng")
    page = st.sidebar.radio(
        "Chọn chức năng",
        [
            "Trang chủ",
            "Xác thực danh tính",
            "Chuyển khoản bảo mật",
            "Giải thích kỹ thuật",
        ],
    )

    if page == "Trang chủ":
        render_home()
    elif page == "Xác thực danh tính":
        render_identity_verification()
    elif page == "Chuyển khoản bảo mật":
        render_secure_transfer()
    else:
        render_technical_explanation()


if __name__ == "__main__":
    main()

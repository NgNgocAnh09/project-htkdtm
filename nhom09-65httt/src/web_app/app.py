"""
Web App tra cứu URL phishing cho Thành viên 5.

Nguyên tắc an toàn: ứng dụng CHỈ nhận chuỗi URL, trích xuất đặc trưng lexical
và gọi mô hình ML. Không gọi requests/socket/DNS, không mở URL đích và không
định tuyến người dùng tới trang đã nhập.
"""

from __future__ import annotations

import sys
from pathlib import Path
from urllib.parse import urlsplit

import streamlit as st

SRC_DIR = Path(__file__).resolve().parents[1]
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from ml_url.predict import check_url  # noqa: E402


OFFICIAL_DOMAINS = {
    "gov.vn", "canhbao.khonggianmang.vn", "congan.gov.vn",
    "vietcombank.com.vn", "techcombank.com.vn", "bidv.com.vn",
    "vietinbank.vn", "agribank.com.vn", "mbbank.com.vn",
    "tpb.vn", "vpbank.com.vn", "vietnampost.vn", "vnpt.com.vn",
}

BLACKLIST_DOMAINS = {
    "verify-account.top", "vietcombank-xacminh.top",
    "xacnhantaikhoan.xyz", "otp-banking.click",
}

SUSPICIOUS_EXTENSIONS = {".tk", ".ml", ".ga", ".cf", ".gq", ".top", ".xyz", ".cfd", ".work"}


def normalize_text_url(value: str) -> str:
    """Chuyển URL defanged sang chuỗi text thuần để phân tích (không truy cập mạng)."""
    result = (value or "").strip()
    result = result.replace("[.]", ".").replace("(.)", ".").replace("[:]", ":")
    if result.lower().startswith("hxxp"):
        result = "http" + result[4:]
    if "://" not in result:
        result = "http://" + result
    return result


def get_hostname(value: str) -> str:
    try:
        host = urlsplit(normalize_text_url(value)).hostname or ""
        return host.lower().strip(".")
    except (TypeError, ValueError):  # pragma: no cover
        return ""


def get_root_domain(host: str) -> str:
    parts = [part for part in host.split(".") if part]
    if len(parts) >= 2:
        return ".".join(parts[-2:])
    return host


def rule_evaluate(value: str) -> dict:
    """Kiểm tra danh sách đen/trắng hoàn toàn offline."""
    host = get_hostname(value)
    root = get_root_domain(host)

    if host in BLACKLIST_DOMAINS or root in BLACKLIST_DOMAINS:
        return {"status": "DENY", "label": "Danh sách đen", "score": 1.0,
                "reason": "Tên miền hoặc miền gốc xuất hiện trong danh sách đen nội bộ."}

    if any(host == domain or host.endswith("." + domain) for domain in OFFICIAL_DOMAINS):
        return {"status": "ALLOW", "label": "Danh sách trắng", "score": 0.0,
                "reason": "Tên miền thuộc danh sách cơ quan/thương hiệu chính thức nội bộ."}

    if any(host.endswith(ext) for ext in SUSPICIOUS_EXTENSIONS):
        return {"status": "WARN", "label": "Cần kiểm tra", "score": 0.65,
                "reason": "Tên miền sử dụng phần mở rộng có mức cảnh giác cao."}

    return {"status": "UNKNOWN", "label": "Chưa có luật đặc biệt", "score": 0.5,
            "reason": "Không khớp danh sách đen hoặc danh sách trắng; cần xem kết quả mô hình."}


def render_url_check(st_module) -> None:
    st_module.title("🛡️ Tra cứu mức độ nghi ngờ URL")
    st_module.caption("Web App an toàn – chỉ phân tích chuỗi ký tự, không truy cập đường dẫn")

    st_module.warning(
        "Không nhập thông tin mật khẩu/OTP. Kết quả dưới đây chỉ là mức nghi ngờ ước tính, "
        "không phải khẳng định chắc chắn URL an toàn hay lừa đảo."
    )

    value = st_module.text_input(
        "Nhập URL nghi ngờ",
        placeholder="Ví dụ: hxxps://vietcombank[.]xac-minh[.]top/login",
    )

    col1, col2 = st_module.columns([1, 4])
    with col1:
        analyze = st_module.button("🔎 Phân tích offline", type="primary")
    with col2:
        st_module.caption("URL đầu vào sẽ được che khi hiển thị để tránh tạo liên kết bấm được.")

    if analyze:
        if not value or len(value.strip()) < 4:
            st_module.error("Vui lòng nhập chuỗi URL hợp lệ để phân tích.")
            return

        rule = rule_evaluate(value)
        try:
            ml_result = check_url(value)
            ml_score = ml_result["diem_nghi_ngo"]
        except Exception as exc:
            ml_result = None
            ml_score = None
            st_module.error(f"Không thể tải mô hình ML: {exc}")

        st_module.subheader("Kết quả tổng hợp")
        st_module.code(ml_result["url_hien_thi"] if ml_result else "Không thể che URL", language="text")

        kpi1, kpi2, kpi3 = st_module.columns(3)
        kpi1.metric("Luật danh sách", rule["label"])
        kpi2.metric("Mức ML", ml_result["muc_do"] if ml_result else "Không khả dụng")
        kpi3.metric("Điểm nghi ngờ", f"{ml_score:.2%}" if ml_score is not None else "N/A")

        if ml_score is not None:
            st_module.progress(min(max(ml_score, 0.0), 1.0))

        st_module.markdown("#### Luật rule-based")
        st_module.info(rule["reason"])

        st_module.markdown("#### Bằng chứng lexical")
        evidence = ml_result["bang_chung"] if ml_result else []
        if evidence:
            for item in evidence:
                st_module.write("• " + item)
        else:
            st_module.write("Không phát hiện dấu hiệu lexical nổi bật trong chuỗi.")

        st_module.markdown("#### Khuyến cáo")
        if ml_result:
            st_module.success(ml_result["khuyen_cao"])
        st_module.caption("Nguồn mô hình: " + (ml_result.get("mo_hinh", "Không có") if ml_result else "Không có"))

        with st_module.expander("Chi tiết đặc trưng (chỉ để đối chiếu kỹ thuật)"):
            st_module.json(ml_result["dac_trung"] if ml_result else {})


def main() -> None:
    st.set_page_config(page_title="Cảnh báo URL an toàn", page_icon="🛡️", layout="wide")

    page = st.sidebar.radio("Chức năng", ["Tra cứu URL", "Dashboard BI"])

    if page == "Tra cứu URL":
        render_url_check(st)
    else:
        try:
            import importlib.util

            dashboard_path = SRC_DIR / "bi" / "dashboard_streamlit.py"
            spec = importlib.util.spec_from_file_location("tv5_dashboard_streamlit", dashboard_path)
            if spec is None or spec.loader is None:
                raise RuntimeError("Không tìm thấy module Dashboard BI")
            dashboard_module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(dashboard_module)
            dashboard_module.render_bi_dashboard(st)
        except Exception as exc:
            st.error(f"Không thể mở Dashboard BI: {exc}")


if __name__ == "__main__":
    main()

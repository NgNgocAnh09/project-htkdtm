"""
Kiểm thử tự động cho module ml_url (TV3).

Chạy (đứng ở thư mục src/):
    python -m pytest -q ml_url/test_ml_url.py
"""
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from predict import check_url, validate_url  # noqa: E402
from predict_batch import kiem_tra_hang_loat  # noqa: E402
from url_features import FEATURE_NAMES, defang, extract_features, refang  # noqa: E402


# ---------- url_features ----------
def test_refang_defang_hai_chieu():
    goc = "http://vi-du.xyz/login"
    da_che = defang(goc)
    assert "[.]" in da_che and da_che.startswith("hxxp")
    assert refang(da_che) == goc


def test_trich_du_dac_trung():
    f = extract_features("hxxp://vietcombank-xacminh[.]top/login")
    for ten in FEATURE_NAMES:
        assert ten in f, f"Thiếu đặc trưng {ten}"


# ---------- validate_url ----------
@pytest.mark.parametrize("dau_vao", ["", "   ", None, 123, "http://"])
def test_url_khong_hop_le_bi_tu_choi(dau_vao):
    with pytest.raises(ValueError):
        validate_url(dau_vao)


def test_url_duoc_bo_khoang_trang():
    assert validate_url("  vi-du.com  ") == "vi-du.com"


# ---------- check_url ----------
def test_url_gia_mao_bi_danh_gia_cao():
    kq = check_url("hxxp://vietcombank-xacminh-taikhoan[.]top/login[.]php")
    assert kq["muc_do"] == "Cao"
    assert kq["diem_nghi_ngo"] >= 0.7
    assert len(kq["bang_chung"]) > 0


def test_url_chinh_thuc_bi_danh_gia_thap():
    kq = check_url("hxxps://www[.]vietcombank[.]com[.]vn/")
    assert kq["muc_do"] == "Thấp"


def test_url_hien_thi_luon_duoc_che():
    kq = check_url("  HTTP://VIETCOMBANK-XACMINH.TOP/LOGIN  ")
    assert kq["url_hien_thi"].lower().startswith("hxxp")
    assert "." not in kq["url_hien_thi"].replace("[.]", "")


# ---------- predict_batch ----------
def test_kiem_tra_hang_loat_khong_dung_khi_gap_url_loi():
    df = kiem_tra_hang_loat([
        "hxxps://www[.]vietcombank[.]com[.]vn/",
        "",
        "hxxp://vietcombank-xacminh-taikhoan[.]top/login[.]php",
    ])
    assert len(df) == 3
    assert (df["muc_do"] == "Không hợp lệ").sum() == 1
    # URL nguy hiểm nhất được xếp lên đầu
    assert df.iloc[0]["muc_do"] == "Cao"

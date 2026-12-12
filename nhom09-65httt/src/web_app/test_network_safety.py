"""
Kiểm thử an toàn mạng cho luồng tra cứu URL của Thành viên 5.
Chạy từ thư mục src:
    python -m unittest web_app/test_network_safety.py
"""

import ast
import socket
import sys
import unittest
from pathlib import Path

SRC_DIR = Path(__file__).resolve().parents[1]
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

try:
    from ml_url.predict import check_url
except Exception as exc:
    check_url = None
    IMPORT_ERROR = exc
else:
    IMPORT_ERROR = None


class NetworkSafetyTest(unittest.TestCase):
    def test_ml_inference_makes_no_network_request(self):
        if check_url is None:
            self.skipTest(f"Môi trường hiện chưa thể import suy luận ML: {IMPORT_ERROR}")

        original_socket = socket.socket
        original_create_connection = socket.create_connection
        original_getaddrinfo = socket.getaddrinfo

        def forbidden(*args, **kwargs):
            raise AssertionError("Phát hiện cố gắng truy cập mạng")

        socket.socket = forbidden
        socket.create_connection = forbidden
        socket.getaddrinfo = forbidden
        try:
            result = check_url("hxxps://vietcombank-xacminh[.]top/login")
            self.assertIn("url_hien_thi", result)
            self.assertIn("diem_nghi_ngo", result)
        finally:
            socket.socket = original_socket
            socket.create_connection = original_create_connection
            socket.getaddrinfo = original_getaddrinfo

    def test_url_source_has_no_network_imports(self):
        banned_roots = {"requests", "socket", "http.client", "urllib.request"}
        for file_path in [
            SRC_DIR / "web_app" / "app.py",
            SRC_DIR / "ml_url" / "predict.py",
            SRC_DIR / "ml_url" / "url_features.py",
        ]:
            tree = ast.parse(file_path.read_text(encoding="utf-8"), filename=str(file_path))
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    names = {alias.name for alias in node.names}
                elif isinstance(node, ast.ImportFrom):
                    names = {node.module or ""}
                else:
                    continue
                self.assertFalse(names & banned_roots,
                                 f"{file_path.name} import gói truy cập mạng: {names & banned_roots}")


if __name__ == "__main__":
    unittest.main(verbosity=2)

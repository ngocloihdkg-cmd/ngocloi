import sys

import requests
from PyQt5.QtWidgets import QApplication, QMainWindow, QMessageBox

try:
    from ui.rsa import Ui_MainWindow
except ModuleNotFoundError:
    from lab03.ui.rsa import Ui_MainWindow


class RSAApp(QMainWindow):
    BASE_URL = "http://127.0.0.1:5000/api/rsa"

    def __init__(self) -> None:
        super().__init__()
        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)
        self._connect_signals()

    def _connect_signals(self) -> None:
        self.ui.btn_gen_keys.clicked.connect(self.generate_keys)
        self.ui.btn_encrypt.clicked.connect(self.encrypt_message)
        self.ui.btn_decrypt.clicked.connect(self.decrypt_message)
        self.ui.btn_sign.clicked.connect(self.sign_message)
        self.ui.btn_verify.clicked.connect(self.verify_signature)

    def _request(self, method: str, endpoint: str, payload: dict | None = None) -> dict:
        url = f"{self.BASE_URL}{endpoint}"
        try:
            response = requests.request(method, url, json=payload, timeout=5)
            response.raise_for_status()
            return response.json()
        except requests.HTTPError:
            try:
                error_message = response.json().get("error", response.text)
            except ValueError:
                error_message = response.text
            raise ValueError(error_message)
        except requests.RequestException as exc:
            raise ConnectionError(
                "Cannot connect to RSA API. Start `python api.py` in the lab03 folder first."
            ) from exc

    def _show_error(self, message: str) -> None:
        QMessageBox.critical(self, "RSA Error", message)

    def _show_info(self, title: str, message: str) -> None:
        QMessageBox.information(self, title, message)

    def generate_keys(self) -> None:
        try:
            data = self._request("POST", "/generate_keys", {"bit_length": 16})
            self._show_info("RSA", data["message"])
        except (ValueError, ConnectionError) as exc:
            self._show_error(str(exc))

    def encrypt_message(self) -> None:
        try:
            data = self._request(
                "POST",
                "/encrypt",
                {"message": self.ui.txt_plain_text.toPlainText()},
            )
            self.ui.txt_cipher_text.setPlainText(data.get("encrypted_message", ""))
        except (ValueError, ConnectionError) as exc:
            self._show_error(str(exc))

    def decrypt_message(self) -> None:
        try:
            data = self._request(
                "POST",
                "/decrypt",
                {"ciphertext": self.ui.txt_cipher_text.toPlainText()},
            )
            self.ui.txt_plain_text.setPlainText(data.get("decrypted_message", ""))
        except (ValueError, ConnectionError) as exc:
            self._show_error(str(exc))

    def sign_message(self) -> None:
        try:
            data = self._request(
                "POST",
                "/sign",
                {"message": self.ui.txt_info.toPlainText()},
            )
            self.ui.txt_sign.setPlainText(data.get("signature", ""))
        except (ValueError, ConnectionError) as exc:
            self._show_error(str(exc))

    def verify_signature(self) -> None:
        try:
            data = self._request(
                "POST",
                "/verify",
                {
                    "message": self.ui.txt_info.toPlainText(),
                    "signature": self.ui.txt_sign.toPlainText(),
                },
            )
            if data.get("is_verified"):
                self._show_info("Verify", "Signature is valid.")
            else:
                self._show_info("Verify", "Signature is invalid.")
        except (ValueError, ConnectionError) as exc:
            self._show_error(str(exc))


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = RSAApp()
    window.show()
    sys.exit(app.exec_())

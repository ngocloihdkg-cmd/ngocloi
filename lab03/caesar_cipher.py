import sys

import requests
from PyQt5.QtWidgets import QApplication, QMainWindow, QMessageBox

try:
    from ui.caesar import Ui_MainWindow
except ImportError as e:
    print(f"Import error: cannot find UI file in the ui folder. {e}")
    sys.exit()


class MyApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)

        try:
            self.ui.btn_encrypt.clicked.connect(self.call_api_encrypt)
            self.ui.btn_decrypt.clicked.connect(self.call_api_decrypt)
        except AttributeError as e:
            print(f"Widget name error in Qt Designer: {e}")

    def _get_key(self) -> int:
        key_text = self.ui.txt_key.toPlainText().strip()
        if not key_text:
            raise ValueError("Key must not be empty.")
        try:
            return int(key_text)
        except ValueError as exc:
            raise ValueError("Key must be an integer.") from exc

    def _post_json(self, url: str, payload: dict) -> dict:
        try:
            response = requests.post(url, json=payload, timeout=5)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as exc:
            raise ConnectionError(
                "Cannot connect to Caesar API. Start the Flask server at http://127.0.0.1:5000 first."
            ) from exc

    def _show_error(self, message: str) -> None:
        QMessageBox.critical(self, "Error", message)

    def call_api_encrypt(self) -> None:
        url = "http://127.0.0.1:5000/api/caesar/encrypt"
        try:
            payload = {
                "plain_text": self.ui.txt_plain_text.toPlainText(),
                "key": self._get_key(),
            }
            data = self._post_json(url, payload)
            self.ui.txt_cipher_text.setPlainText(data.get("encrypted_text", ""))
        except (ValueError, ConnectionError) as exc:
            self._show_error(str(exc))

    def call_api_decrypt(self) -> None:
        url = "http://127.0.0.1:5000/api/caesar/decrypt"
        try:
            payload = {
                "cipher_text": self.ui.txt_cipher_text.toPlainText(),
                "key": self._get_key(),
            }
            data = self._post_json(url, payload)
            self.ui.txt_plain_text.setPlainText(data.get("decrypted_text", ""))
        except (ValueError, ConnectionError) as exc:
            self._show_error(str(exc))


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MyApp()
    window.show()
    print("UI started.")
    sys.exit(app.exec_())

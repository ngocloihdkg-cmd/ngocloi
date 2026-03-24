from flask import Flask, jsonify, request

from cipher.caesar import CaesarCipher
from cipher.rsa import RSACipher


app = Flask(__name__)
caesar_cipher = CaesarCipher()
rsa_cipher = RSACipher()


def _get_json() -> dict:
    return request.get_json(silent=True) or {}


def _json_error(message: str, status_code: int = 400):
    return jsonify({"error": message}), status_code


@app.route("/")
def health():
    return jsonify(
        {
            "message": "Cipher API is running",
            "endpoints": [
                "/api/caesar/encrypt",
                "/api/caesar/decrypt",
                "/api/rsa/generate_keys",
                "/api/rsa/encrypt",
                "/api/rsa/decrypt",
                "/api/rsa/sign",
                "/api/rsa/verify",
            ],
        }
    )


@app.route("/api/caesar/encrypt", methods=["POST"])
def caesar_encrypt():
    data = _get_json()
    plain_text = data.get("plain_text", "")
    try:
        key = int(data.get("key", 0))
    except (TypeError, ValueError):
        return _json_error("key must be an integer.")
    return jsonify({"encrypted_text": caesar_cipher.encrypt_text(plain_text, key)})


@app.route("/api/caesar/decrypt", methods=["POST"])
def caesar_decrypt():
    data = _get_json()
    cipher_text = data.get("cipher_text", "")
    try:
        key = int(data.get("key", 0))
    except (TypeError, ValueError):
        return _json_error("key must be an integer.")
    return jsonify({"decrypted_text": caesar_cipher.decrypt_text(cipher_text, key)})


@app.route("/api/rsa/generate_keys", methods=["GET", "POST"])
def generate_keys():
    data = _get_json()
    try:
        bit_length = int(data.get("bit_length", 16))
        key_pair = rsa_cipher.generate_keys(bit_length)
    except ValueError as exc:
        return _json_error(str(exc))
    return jsonify(
        {
            "message": "RSA keys generated successfully.",
            "public_key": {"e": key_pair.public_key[0], "n": key_pair.public_key[1]},
            "private_key": {"d": key_pair.private_key[0], "n": key_pair.private_key[1]},
        }
    )


@app.route("/api/rsa/encrypt", methods=["POST"])
def encrypt():
    data = _get_json()
    message = data.get("message", "")
    if not isinstance(message, str):
        return _json_error("message must be a string.")
    try:
        encrypted_message = rsa_cipher.encrypt(message)
    except ValueError as exc:
        return _json_error(str(exc))
    return jsonify({"encrypted_message": encrypted_message})


@app.route("/api/rsa/decrypt", methods=["POST"])
def decrypt():
    data = _get_json()
    ciphertext = data.get("ciphertext", "")
    try:
        decrypted_message = rsa_cipher.decrypt(ciphertext)
    except ValueError as exc:
        return _json_error(str(exc))
    return jsonify({"decrypted_message": decrypted_message})


@app.route("/api/rsa/sign", methods=["POST"])
def sign():
    data = _get_json()
    message = data.get("message", "")
    if not isinstance(message, str):
        return _json_error("message must be a string.")
    try:
        signature = rsa_cipher.sign(message)
    except ValueError as exc:
        return _json_error(str(exc))
    return jsonify({"signature": signature})


@app.route("/api/rsa/verify", methods=["POST"])
def verify():
    data = _get_json()
    message = data.get("message", "")
    signature = data.get("signature", "")
    if not isinstance(message, str):
        return _json_error("message must be a string.")
    try:
        is_verified = rsa_cipher.verify(message, signature)
    except ValueError as exc:
        return _json_error(str(exc))
    return jsonify({"is_verified": is_verified})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)

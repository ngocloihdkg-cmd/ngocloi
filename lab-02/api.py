from flask import Flask, jsonify, request

from cipher.caesar.caesar_cipher import CaesarCipher
from cipher.playfair.playfair_cipher import PlayFairCipher
from cipher.railfence.railfence_cipher import RailFenceCipher
from cipher.vigenere.vigenere_cipher import VigenereCipher


app = Flask(__name__)

caesar_cipher = CaesarCipher()
vigenere_cipher = VigenereCipher()
railfence_cipher = RailFenceCipher()
playfair_cipher = PlayFairCipher()


def _get_json():
    return request.get_json(silent=True) or {}


@app.route("/")
def health():
    return jsonify(
        {
            "message": "Cipher API is running",
            "algorithms": ["caesar", "vigenere", "railfence", "playfair"],
        }
    )


@app.route("/api/caesar/encrypt", methods=["POST"])
def caesar_encrypt():
    data = _get_json()
    text = data.get("plain_text", "")
    key = int(data.get("key", 0))
    return jsonify({"encrypted_text": caesar_cipher.encrypt_text(text, key)})


@app.route("/api/caesar/decrypt", methods=["POST"])
def caesar_decrypt():
    data = _get_json()
    text = data.get("cipher_text", "")
    key = int(data.get("key", 0))
    return jsonify({"decrypted_text": caesar_cipher.decrypt_text(text, key)})


@app.route("/api/vigenere/encrypt", methods=["POST"])
def vigenere_encrypt():
    data = _get_json()
    text = data.get("plain_text", "")
    key = data.get("key", "")
    return jsonify({"encrypted_text": vigenere_cipher.vigenere_encrypt(text, key)})


@app.route("/api/vigenere/decrypt", methods=["POST"])
def vigenere_decrypt():
    data = _get_json()
    text = data.get("cipher_text", "")
    key = data.get("key", "")
    return jsonify({"decrypted_text": vigenere_cipher.vigenere_decrypt(text, key)})


@app.route("/api/railfence/encrypt", methods=["POST"])
def railfence_encrypt():
    data = _get_json()
    text = data.get("plain_text", "")
    rails = int(data.get("key", 2))
    return jsonify({"encrypted_text": railfence_cipher.rail_fence_encrypt(text, rails)})


@app.route("/api/railfence/decrypt", methods=["POST"])
def railfence_decrypt():
    data = _get_json()
    text = data.get("cipher_text", "")
    rails = int(data.get("key", 2))
    return jsonify({"decrypted_text": railfence_cipher.rail_fence_decrypt(text, rails)})


@app.route("/api/playfair/creatematrix", methods=["POST"])
def playfair_create_matrix():
    data = _get_json()
    key = data.get("key", "")
    matrix = playfair_cipher.create_playfair_matrix(key)
    return jsonify({"playfair_matrix": matrix})


@app.route("/api/playfair/encrypt", methods=["POST"])
def playfair_encrypt():
    data = _get_json()
    key = data.get("key", "")
    text = data.get("plain_text", "")
    matrix = playfair_cipher.create_playfair_matrix(key)
    return jsonify({"encrypted_text": playfair_cipher.playfair_encrypt(text, matrix)})


@app.route("/api/playfair/decrypt", methods=["POST"])
def playfair_decrypt():
    data = _get_json()
    key = data.get("key", "")
    text = data.get("cipher_text", "")
    matrix = playfair_cipher.create_playfair_matrix(key)
    return jsonify({"decrypted_text": playfair_cipher.playfair_decrypt(text, matrix)})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)

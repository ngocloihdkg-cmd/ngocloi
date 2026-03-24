from flask import Flask, abort, render_template, request

from cipher.playfair.playfair_cipher import PlayFairCipher
from cipher.railfence.railfence_cipher import RailFenceCipher
from cipher.transposition.transposition_cipher import TranspositionCipher
from cipher.vigenere.vigenere_cipher import VigenereCipher


app = Flask(__name__)

vigenere_cipher = VigenereCipher()
railfence_cipher = RailFenceCipher()
playfair_cipher = PlayFairCipher()
transposition_cipher = TranspositionCipher()


def _normalize_alpha_key(key: str) -> str:
    normalized = "".join(char for char in key.upper() if char.isascii() and char.isalpha())
    if not normalized:
        raise ValueError("Key phai chua it nhat mot chu cai A-Z.")
    return normalized


def _normalize_rail_key(key: str) -> int:
    try:
        rails = int(key)
    except ValueError as exc:
        raise ValueError("Rail Fence can khoa so nguyen.") from exc

    if rails < 2:
        raise ValueError("So rail phai lon hon hoac bang 2.")

    return rails


def _normalize_playfair_text(text: str) -> str:
    normalized = "".join(char for char in text.upper() if char.isascii() and char.isalpha())
    normalized = normalized.replace("J", "I")
    if not normalized:
        raise ValueError("Playfair chi xu ly chu cai A-Z.")
    return normalized


def _vigenere_encrypt(text: str, key: str) -> str:
    return vigenere_cipher.vigenere_encrypt(text, _normalize_alpha_key(key))


def _vigenere_decrypt(text: str, key: str) -> str:
    return vigenere_cipher.vigenere_decrypt(text, _normalize_alpha_key(key))


def _railfence_encrypt(text: str, key: str) -> str:
    return railfence_cipher.rail_fence_encrypt(text, _normalize_rail_key(key))


def _railfence_decrypt(text: str, key: str) -> str:
    return railfence_cipher.rail_fence_decrypt(text, _normalize_rail_key(key))


def _playfair_encrypt(text: str, key: str) -> str:
    matrix = playfair_cipher.create_playfair_matrix(_normalize_alpha_key(key))
    return playfair_cipher.playfair_encrypt(_normalize_playfair_text(text), matrix)


def _playfair_decrypt(text: str, key: str) -> str:
    matrix = playfair_cipher.create_playfair_matrix(_normalize_alpha_key(key))
    return playfair_cipher.playfair_decrypt(_normalize_playfair_text(text), matrix)


CIPHERS = {
    "vigenere": {
        "title": "Vigenere Cipher",
        "headline": "Ma hoa da bang bang keyword chu cai",
        "description": "Ky tu khong phai A-Z se duoc giu nguyen trong qua trinh ma hoa va giai ma.",
        "key_label": "Keyword",
        "key_placeholder": "Vi du: HUTECH",
        "key_type": "text",
        "note": "Su dung keyword gom cac chu cai A-Z.",
        "encryptor": _vigenere_encrypt,
        "decryptor": _vigenere_decrypt,
    },
    "railfence": {
        "title": "Rail Fence Cipher",
        "headline": "Ma hoa zig-zag theo so rail",
        "description": "Ban nhap plain text va so rail, he thong se tao cipher text theo kieu doc tung hang.",
        "key_label": "Rails",
        "key_placeholder": "Vi du: 3",
        "key_type": "number",
        "note": "Khoa phai la so nguyen lon hon hoac bang 2.",
        "encryptor": _railfence_encrypt,
        "decryptor": _railfence_decrypt,
    },
    "playfair": {
        "title": "Playfair Cipher",
        "headline": "Ma hoa cap ky tu voi bang 5x5",
        "description": "Ung dung tu dong gop J thanh I, bo ky tu ngoai A-Z va chen X neu can.",
        "key_label": "Keyword",
        "key_placeholder": "Vi du: SECURITY",
        "key_type": "text",
        "note": "Playfair chi xu ly ky tu A-Z va quy uoc I/J dung chung.",
        "encryptor": _playfair_encrypt,
        "decryptor": _playfair_decrypt,
    },
    "transposition": {
        "title": "Columnar Transposition",
        "headline": "Sap cot theo keyword hoac khoa so",
        "description": "Ho tro khoa chu va khoa so dang hoan vi 1..n, vi du 3142.",
        "key_label": "Key",
        "key_placeholder": "Vi du: HUTECH hoac 3142",
        "key_type": "text",
        "note": "Neu dung khoa so, hay nhap day so khong lap tu 1 den n.",
        "encryptor": transposition_cipher.encrypt_text,
        "decryptor": transposition_cipher.decrypt_text,
    },
}


@app.context_processor
def inject_navigation():
    return {"nav_items": CIPHERS}


def _default_state():
    return {
        "encrypt_form": {"text": "", "key": ""},
        "decrypt_form": {"text": "", "key": ""},
        "encrypt_result": None,
        "decrypt_result": None,
        "encrypt_error": None,
        "decrypt_error": None,
    }


def _get_cipher(slug: str):
    cipher = CIPHERS.get(slug)
    if not cipher:
        abort(404)
    return cipher


def _render_cipher(slug: str, state=None):
    cipher = _get_cipher(slug)
    page_state = _default_state()
    if state:
        page_state.update(state)
    return render_template("cipher.html", slug=slug, cipher=cipher, **page_state)


@app.get("/")
def home():
    return render_template("index.html", ciphers=CIPHERS)


@app.get("/<slug>")
def cipher_page(slug: str):
    return _render_cipher(slug)


@app.post("/<slug>/encrypt")
def encrypt(slug: str):
    cipher = _get_cipher(slug)
    text = request.form.get("text", "")
    key = request.form.get("key", "")
    state = _default_state()
    state["encrypt_form"] = {"text": text, "key": key}

    if not text:
        state["encrypt_error"] = "Vui long nhap plain text."
        return _render_cipher(slug, state)

    try:
        state["encrypt_result"] = cipher["encryptor"](text, key)
    except ValueError as exc:
        state["encrypt_error"] = str(exc)

    return _render_cipher(slug, state)


@app.post("/<slug>/decrypt")
def decrypt(slug: str):
    cipher = _get_cipher(slug)
    text = request.form.get("text", "")
    key = request.form.get("key", "")
    state = _default_state()
    state["decrypt_form"] = {"text": text, "key": key}

    if not text:
        state["decrypt_error"] = "Vui long nhap cipher text."
        return _render_cipher(slug, state)

    try:
        state["decrypt_result"] = cipher["decryptor"](text, key)
    except ValueError as exc:
        state["decrypt_error"] = str(exc)

    return _render_cipher(slug, state)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5050, debug=True)

class CaesarCipher:
    def __init__(self):
        pass

    def _shift_char(self, char: str, shift: int) -> str:
        if not (char.isascii() and char.isalpha()):
            return char
        if char.isupper():
            return chr((ord(char) - ord("A") + shift) % 26 + ord("A"))
        return chr((ord(char) - ord("a") + shift) % 26 + ord("a"))

    def encrypt_text(self, text: str, key: int) -> str:
        return "".join(self._shift_char(char, key) for char in text)

    def decrypt_text(self, text: str, key: int) -> str:
        return "".join(self._shift_char(char, -key) for char in text)


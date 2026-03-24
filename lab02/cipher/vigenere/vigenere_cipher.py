class VigenereCipher:
    def __init__(self):
        pass

    def _shift_character(self, char, shift):
        if not (char.isascii() and char.isalpha()):
            return char
        if char.isupper():
            return chr((ord(char) - ord('A') + shift) % 26 + ord('A'))
        return chr((ord(char) - ord('a') + shift) % 26 + ord('a'))

    def vigenere_encrypt(self, plain_text, key):
        encrypted_text = ""
        key_index = 0
        for char in plain_text:
            if char.isascii() and char.isalpha():
                key_shift = ord(key[key_index % len(key)].upper()) - ord('A')
                encrypted_text += self._shift_character(char, key_shift)
                key_index += 1
            else:
                encrypted_text += char
        return encrypted_text

    def vigenere_decrypt(self, encrypted_text, key):
        decrypted_text = ""
        key_index = 0
        for char in encrypted_text:
            if char.isascii() and char.isalpha():
                key_shift = ord(key[key_index % len(key)].upper()) - ord('A')
                decrypted_text += self._shift_character(char, -key_shift)
                key_index += 1
            else:
                decrypted_text += char
        return decrypted_text

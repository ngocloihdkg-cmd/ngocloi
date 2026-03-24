class PlayFairCipher:
    def __init__(self):
        pass

    def _clean_text(self, text):
        cleaned_text = []
        for char in text.upper():
            if char.isascii() and char.isalpha():
                cleaned_text.append("I" if char == "J" else char)
        return "".join(cleaned_text)

    def create_playfair_matrix(self, key):
        key = self._clean_text(key)
        key_set = []
        for char in key:
            if char not in key_set:
                key_set.append(char)

        alphabet = "ABCDEFGHIKLMNOPQRSTUVWXYZ"
        for char in alphabet:
            if char not in key_set:
                key_set.append(char)

        return [key_set[i:i + 5] for i in range(0, 25, 5)]

    def find_letter_coords(self, matrix, letter):
        for row in range(5):
            for col in range(5):
                if matrix[row][col] == letter:
                    return row, col
        return None, None

    def playfair_encrypt(self, plain_text, matrix):
        plain_text = self._clean_text(plain_text)
        prepared_text = ""
        index = 0

        while index < len(plain_text):
            first = plain_text[index]
            second = plain_text[index + 1] if (index + 1) < len(plain_text) else "X"

            if first == second:
                prepared_text += first + "X"
                index += 1
            else:
                prepared_text += first + second
                index += 2

        encrypted_text = ""
        for index in range(0, len(prepared_text), 2):
            row1, col1 = self.find_letter_coords(matrix, prepared_text[index])
            row2, col2 = self.find_letter_coords(matrix, prepared_text[index + 1])

            if row1 == row2:
                encrypted_text += matrix[row1][(col1 + 1) % 5] + matrix[row2][(col2 + 1) % 5]
            elif col1 == col2:
                encrypted_text += matrix[(row1 + 1) % 5][col1] + matrix[(row2 + 1) % 5][col2]
            else:
                encrypted_text += matrix[row1][col2] + matrix[row2][col1]

        return encrypted_text

    def playfair_decrypt(self, cipher_text, matrix):
        cipher_text = self._clean_text(cipher_text)
        if len(cipher_text) % 2 != 0:
            cipher_text += "X"

        decrypted_text = ""
        for index in range(0, len(cipher_text), 2):
            row1, col1 = self.find_letter_coords(matrix, cipher_text[index])
            row2, col2 = self.find_letter_coords(matrix, cipher_text[index + 1])

            if row1 == row2:
                decrypted_text += matrix[row1][(col1 - 1) % 5] + matrix[row2][(col2 - 1) % 5]
            elif col1 == col2:
                decrypted_text += matrix[(row1 - 1) % 5][col1] + matrix[(row2 - 1) % 5][col2]
            else:
                decrypted_text += matrix[row1][col2] + matrix[row2][col1]

        return decrypted_text

import math


class TranspositionCipher:
    def __init__(self):
        pass

    def _column_order(self, key: str):
        normalized = "".join(char for char in key.strip() if not char.isspace())
        if not normalized:
            raise ValueError("Transposition can mot key khong rong.")

        if normalized.isdigit():
            digits = [int(char) for char in normalized]
            expected = list(range(1, len(digits) + 1))
            if sorted(digits) != expected:
                raise ValueError("Khoa so phai la hoan vi 1..n, vi du 3142.")
            order = sorted(range(len(digits)), key=lambda index: digits[index])
            return normalized, order

        ranked_key = normalized.upper()
        order = sorted(range(len(ranked_key)), key=lambda index: (ranked_key[index], index))
        return normalized, order

    def encrypt_text(self, plain_text: str, key: str) -> str:
        normalized_key, order = self._column_order(key)
        columns = len(normalized_key)
        rows = math.ceil(len(plain_text) / columns) if plain_text else 0

        grid = [[""] * columns for _ in range(rows)]
        cursor = 0
        for row in range(rows):
            for column in range(columns):
                if cursor < len(plain_text):
                    grid[row][column] = plain_text[cursor]
                    cursor += 1

        encrypted_text = []
        for column in order:
            for row in range(rows):
                if grid[row][column]:
                    encrypted_text.append(grid[row][column])

        return "".join(encrypted_text)

    def decrypt_text(self, cipher_text: str, key: str) -> str:
        normalized_key, order = self._column_order(key)
        columns = len(normalized_key)
        if not cipher_text:
            return ""

        rows = math.ceil(len(cipher_text) / columns)
        full_columns = len(cipher_text) % columns
        if full_columns == 0:
            full_columns = columns

        column_lengths = {
            column: rows if column < full_columns else rows - 1
            for column in range(columns)
        }

        column_values = {}
        cursor = 0
        for column in order:
            length = column_lengths[column]
            column_values[column] = list(cipher_text[cursor:cursor + length])
            cursor += length

        plain_text = []
        for row in range(rows):
            for column in range(columns):
                column_data = column_values[column]
                if row < len(column_data):
                    plain_text.append(column_data[row])

        return "".join(plain_text)

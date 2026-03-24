import hashlib
import random
from dataclasses import dataclass
from math import gcd


@dataclass
class KeyPair:
    public_key: tuple[int, int]
    private_key: tuple[int, int]


class RSACipher:
    def __init__(self) -> None:
        self.public_key: tuple[int, int] | None = None
        self.private_key: tuple[int, int] | None = None

    def generate_keys(self, bit_length: int = 16) -> KeyPair:
        if bit_length < 16:
            raise ValueError("bit_length must be at least 16.")

        half_bits = bit_length // 2
        p = self._generate_prime(half_bits)
        q = self._generate_prime(half_bits)
        while q == p:
            q = self._generate_prime(half_bits)

        n = p * q
        phi = (p - 1) * (q - 1)

        e = 65537
        if gcd(e, phi) != 1:
            e = 3
            while gcd(e, phi) != 1:
                e += 2

        d = pow(e, -1, phi)
        self.public_key = (e, n)
        self.private_key = (d, n)
        return KeyPair(self.public_key, self.private_key)

    def encrypt(self, message: str) -> str:
        if not self.public_key:
            raise ValueError("Keys have not been generated yet.")
        e, n = self.public_key
        blocks = [str(pow(ord(char), e, n)) for char in message]
        return " ".join(blocks)

    def decrypt(self, ciphertext: str | list[int] | list[str]) -> str:
        if not self.private_key:
            raise ValueError("Keys have not been generated yet.")
        d, n = self.private_key
        blocks = self._normalize_blocks(ciphertext)
        return "".join(chr(pow(block, d, n)) for block in blocks)

    def sign(self, message: str) -> str:
        if not self.private_key:
            raise ValueError("Keys have not been generated yet.")
        d, n = self.private_key
        digest = self._hash_message(message)
        return str(pow(digest, d, n))

    def verify(self, message: str, signature: str | int) -> bool:
        if not self.public_key:
            raise ValueError("Keys have not been generated yet.")
        e, n = self.public_key
        digest = self._hash_message(message)
        signature_value = int(signature)
        return pow(signature_value, e, n) == digest

    def export_public_key(self) -> dict[str, int] | None:
        if not self.public_key:
            return None
        e, n = self.public_key
        return {"e": e, "n": n}

    def export_private_key(self) -> dict[str, int] | None:
        if not self.private_key:
            return None
        d, n = self.private_key
        return {"d": d, "n": n}

    def _normalize_blocks(self, ciphertext: str | list[int] | list[str]) -> list[int]:
        if isinstance(ciphertext, str):
            stripped = ciphertext.strip()
            if not stripped:
                return []
            return [int(part) for part in stripped.split()]
        return [int(part) for part in ciphertext]

    def _hash_message(self, message: str) -> int:
        if not self.public_key:
            raise ValueError("Keys have not been generated yet.")
        _, n = self.public_key
        digest = hashlib.sha256(message.encode("utf-8")).hexdigest()
        return int(digest, 16) % n

    def _generate_prime(self, bit_length: int) -> int:
        while True:
            candidate = random.getrandbits(bit_length)
            candidate |= (1 << (bit_length - 1)) | 1
            if self._is_probable_prime(candidate):
                return candidate

    def _is_probable_prime(self, number: int, rounds: int = 8) -> bool:
        if number < 2:
            return False
        small_primes = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29)
        for prime in small_primes:
            if number == prime:
                return True
            if number % prime == 0:
                return False

        s = 0
        d = number - 1
        while d % 2 == 0:
            s += 1
            d //= 2

        for _ in range(rounds):
            a = random.randrange(2, number - 1)
            x = pow(a, d, number)
            if x in (1, number - 1):
                continue
            for _ in range(s - 1):
                x = pow(x, 2, number)
                if x == number - 1:
                    break
            else:
                return False
        return True

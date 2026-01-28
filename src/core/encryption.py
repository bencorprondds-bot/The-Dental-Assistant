"""
Field-level encryption for PHI data.

Implements AES-256-GCM encryption for sensitive fields stored in the database.
Uses the cryptography library for FIPS-compliant encryption.

SECURITY NOTES:
- The encryption key should be stored in the OS keyring, not in code or config files
- Each encrypted value includes a unique nonce/IV for security
- GCM mode provides both confidentiality and authenticity
"""

import base64
import os
from typing import Any

from cryptography.hazmat.primitives.ciphers.aead import AESGCM

# Key size for AES-256
KEY_SIZE = 32  # 256 bits
NONCE_SIZE = 12  # 96 bits recommended for GCM


class EncryptionService:
    """
    Handles field-level encryption and decryption of PHI.

    Uses AES-256-GCM for authenticated encryption.
    """

    def __init__(self, key: bytes | None = None):
        """
        Initialize the encryption service.

        Args:
            key: 32-byte encryption key. If None, must call set_key() before use.
        """
        self._aesgcm: AESGCM | None = None
        if key:
            self.set_key(key)

    def set_key(self, key: bytes) -> None:
        """
        Set the encryption key.

        Args:
            key: 32-byte (256-bit) encryption key.

        Raises:
            ValueError: If key is not exactly 32 bytes.
        """
        if len(key) != KEY_SIZE:
            raise ValueError(f"Encryption key must be {KEY_SIZE} bytes (256 bits)")
        self._aesgcm = AESGCM(key)

    @staticmethod
    def generate_key() -> bytes:
        """
        Generate a new random encryption key.

        Returns:
            32-byte random key suitable for AES-256.
        """
        return os.urandom(KEY_SIZE)

    @staticmethod
    def key_to_base64(key: bytes) -> str:
        """Convert key to base64 string for storage in keyring."""
        return base64.b64encode(key).decode("utf-8")

    @staticmethod
    def key_from_base64(key_b64: str) -> bytes:
        """Convert base64 string back to key bytes."""
        return base64.b64decode(key_b64.encode("utf-8"))

    def encrypt(self, plaintext: str | bytes) -> bytes:
        """
        Encrypt data using AES-256-GCM.

        Args:
            plaintext: Data to encrypt (string or bytes).

        Returns:
            Encrypted data with nonce prepended (nonce + ciphertext + tag).

        Raises:
            RuntimeError: If encryption key not set.
        """
        if self._aesgcm is None:
            raise RuntimeError("Encryption key not set. Call set_key() first.")

        # Convert string to bytes if needed
        if isinstance(plaintext, str):
            plaintext = plaintext.encode("utf-8")

        # Generate unique nonce for this encryption
        nonce = os.urandom(NONCE_SIZE)

        # Encrypt (GCM includes authentication tag)
        ciphertext = self._aesgcm.encrypt(nonce, plaintext, associated_data=None)

        # Return nonce + ciphertext (tag is appended by GCM)
        return nonce + ciphertext

    def decrypt(self, encrypted_data: bytes) -> str:
        """
        Decrypt data encrypted with AES-256-GCM.

        Args:
            encrypted_data: Encrypted data (nonce + ciphertext + tag).

        Returns:
            Decrypted plaintext as string.

        Raises:
            RuntimeError: If encryption key not set.
            cryptography.exceptions.InvalidTag: If data was tampered with.
        """
        if self._aesgcm is None:
            raise RuntimeError("Encryption key not set. Call set_key() first.")

        # Extract nonce from beginning
        nonce = encrypted_data[:NONCE_SIZE]
        ciphertext = encrypted_data[NONCE_SIZE:]

        # Decrypt and verify authenticity
        plaintext = self._aesgcm.decrypt(nonce, ciphertext, associated_data=None)

        return plaintext.decode("utf-8")

    def encrypt_field(self, value: Any) -> bytes | None:
        """
        Encrypt a field value, handling None values.

        Args:
            value: Value to encrypt (will be converted to string).

        Returns:
            Encrypted bytes or None if input is None.
        """
        if value is None:
            return None
        return self.encrypt(str(value))

    def decrypt_field(self, encrypted_value: bytes | None) -> str | None:
        """
        Decrypt a field value, handling None values.

        Args:
            encrypted_value: Encrypted bytes or None.

        Returns:
            Decrypted string or None if input is None.
        """
        if encrypted_value is None:
            return None
        return self.decrypt(encrypted_value)


def get_or_create_key_from_keyring(service_name: str = "dental_verifier") -> bytes:
    """
    Retrieve encryption key from OS keyring, or create and store a new one.

    This is the recommended way to manage the encryption key in production.

    Args:
        service_name: Service identifier for keyring storage.

    Returns:
        32-byte encryption key.
    """
    import keyring

    key_name = f"{service_name}_encryption_key"

    # Try to retrieve existing key
    stored_key = keyring.get_password(service_name, key_name)

    if stored_key:
        return EncryptionService.key_from_base64(stored_key)

    # Generate and store new key
    new_key = EncryptionService.generate_key()
    key_b64 = EncryptionService.key_to_base64(new_key)
    keyring.set_password(service_name, key_name, key_b64)

    return new_key

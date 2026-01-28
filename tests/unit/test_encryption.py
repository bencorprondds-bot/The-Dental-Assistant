"""Tests for encryption service."""

import pytest
from src.core.encryption import EncryptionService, KEY_SIZE


class TestEncryptionService:
    """Tests for the EncryptionService class."""

    def test_generate_key_length(self):
        """Generated key should be 32 bytes (256 bits)."""
        key = EncryptionService.generate_key()
        assert len(key) == KEY_SIZE

    def test_generate_key_randomness(self):
        """Each generated key should be unique."""
        key1 = EncryptionService.generate_key()
        key2 = EncryptionService.generate_key()
        assert key1 != key2

    def test_key_to_from_base64(self):
        """Key should survive base64 round-trip."""
        key = EncryptionService.generate_key()
        b64 = EncryptionService.key_to_base64(key)
        recovered = EncryptionService.key_from_base64(b64)
        assert key == recovered

    def test_encrypt_decrypt_string(self):
        """String should survive encryption round-trip."""
        service = EncryptionService(EncryptionService.generate_key())

        plaintext = "Patient Name: John Doe"
        encrypted = service.encrypt(plaintext)
        decrypted = service.decrypt(encrypted)

        assert decrypted == plaintext

    def test_encrypt_decrypt_bytes(self):
        """Bytes should survive encryption round-trip."""
        service = EncryptionService(EncryptionService.generate_key())

        plaintext = b"Binary data \x00\x01\x02"
        encrypted = service.encrypt(plaintext)
        decrypted = service.decrypt(encrypted)

        assert decrypted == plaintext.decode("utf-8")

    def test_encrypted_data_is_different(self):
        """Same plaintext encrypted twice should produce different ciphertext."""
        service = EncryptionService(EncryptionService.generate_key())

        plaintext = "Same message"
        encrypted1 = service.encrypt(plaintext)
        encrypted2 = service.encrypt(plaintext)

        # Different due to random nonce
        assert encrypted1 != encrypted2

        # But both decrypt to same value
        assert service.decrypt(encrypted1) == service.decrypt(encrypted2) == plaintext

    def test_invalid_key_length_raises(self):
        """Invalid key length should raise ValueError."""
        with pytest.raises(ValueError):
            EncryptionService(b"too short")

    def test_no_key_set_raises(self):
        """Encrypting without key should raise RuntimeError."""
        service = EncryptionService()

        with pytest.raises(RuntimeError):
            service.encrypt("test")

    def test_encrypt_field_none(self):
        """encrypt_field should handle None values."""
        service = EncryptionService(EncryptionService.generate_key())

        assert service.encrypt_field(None) is None

    def test_decrypt_field_none(self):
        """decrypt_field should handle None values."""
        service = EncryptionService(EncryptionService.generate_key())

        assert service.decrypt_field(None) is None

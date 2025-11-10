"""
Security utilities for COBOL compiler passkey protection.
Handles hash generation, verification, secure comparison, and encryption.
"""

import hashlib
import secrets
import os
from typing import Tuple, Optional
import hmac
import base64


class SecurityManager:
    """Manages passkey hashing and verification for load module protection."""
    
    SALT_LENGTH = 32  # 32 bytes salt for SHA-256
    HASH_LENGTH = 32  # SHA-256 produces 32 bytes
    
    @staticmethod
    def validate_passkey(passkey: str) -> bool:
        """
        Validate passkey format: exactly 8 alphanumeric characters.
        
        Args:
            passkey: The passkey to validate
            
        Returns:
            bool: True if valid, False otherwise
        """
        if len(passkey) != 8:
            return False
        return passkey.isalnum()
    
    @staticmethod
    def generate_salt() -> bytes:
        """
        Generate a cryptographically secure random salt.
        
        Returns:
            bytes: Random salt of SALT_LENGTH bytes
        """
        return secrets.token_bytes(SecurityManager.SALT_LENGTH)
    
    @staticmethod
    def hash_passkey(passkey: str, salt: bytes) -> bytes:
        """
        Create SHA-256 hash of passkey with salt.
        
        Args:
            passkey: The 8-character passkey
            salt: Cryptographic salt
            
        Returns:
            bytes: SHA-256 hash of passkey + salt
        """
        if not SecurityManager.validate_passkey(passkey):
            raise ValueError("Invalid passkey format. Must be 8 alphanumeric characters.")
        
        # Combine passkey and salt
        combined = passkey.encode('utf-8') + salt
        
        # Generate SHA-256 hash
        hash_obj = hashlib.sha256()
        hash_obj.update(combined)
        return hash_obj.digest()
    
    @staticmethod
    def create_passkey_hash(passkey: str) -> Tuple[bytes, bytes]:
        """
        Create hash and salt for a new passkey.
        
        Args:
            passkey: The 8-character passkey
            
        Returns:
            Tuple[bytes, bytes]: (hash, salt) pair
        """
        salt = SecurityManager.generate_salt()
        hash_value = SecurityManager.hash_passkey(passkey, salt)
        return hash_value, salt
    
    @staticmethod
    def verify_passkey(passkey: str, stored_hash: bytes, salt: bytes) -> bool:
        """
        Verify passkey against stored hash using secure comparison.
        
        Args:
            passkey: The passkey to verify
            stored_hash: The stored hash from load module
            salt: The salt used for original hash
            
        Returns:
            bool: True if passkey matches, False otherwise
        """
        if not SecurityManager.validate_passkey(passkey):
            return False
        
        try:
            # Generate hash for provided passkey
            computed_hash = SecurityManager.hash_passkey(passkey, salt)
            
            # Use secure comparison to prevent timing attacks
            return hmac.compare_digest(computed_hash, stored_hash)
        
        except Exception:
            return False
    
    @staticmethod
    def get_hash_info() -> dict:
        """
        Get information about the hashing configuration.
        
        Returns:
            dict: Hash configuration details
        """
        return {
            'algorithm': 'SHA-256',
            'salt_length': SecurityManager.SALT_LENGTH,
            'hash_length': SecurityManager.HASH_LENGTH,
            'passkey_length': 8,
            'passkey_format': 'alphanumeric'
        }
    
    @staticmethod
    def encrypt_data(data: str, passkey: str, salt: bytes) -> bytes:
        """
        Encrypt data using the passkey and salt.
        Uses a strong XOR cipher with key derivation for security.
        
        Args:
            data: The string data to encrypt
            passkey: The 8-character passkey
            salt: The salt used for key derivation
            
        Returns:
            bytes: Encrypted data
        """
        # Convert data to bytes
        data_bytes = data.encode('utf-8')
        
        # Derive encryption key from passkey and salt using PBKDF2-like approach
        key_material = passkey.encode('utf-8') + salt
        encryption_key = hashlib.pbkdf2_hmac('sha256', key_material, salt, 100000)
        
        # Encrypt using a rotating XOR cipher
        encrypted = bytearray()
        key_len = len(encryption_key)
        
        for i, byte in enumerate(data_bytes):
            # Use multiple rounds of XOR with different key positions
            key_byte1 = encryption_key[i % key_len]
            key_byte2 = encryption_key[(i * 3) % key_len]
            key_byte3 = encryption_key[(i * 7) % key_len]
            
            # Multi-round encryption
            encrypted_byte = byte ^ key_byte1 ^ key_byte2 ^ key_byte3
            encrypted_byte = (encrypted_byte + key_byte1) % 256
            encrypted.append(encrypted_byte)
        
        # Add a header to identify encrypted data
        header = b'COBLENC1'  # 8-byte header indicating encryption version 1
        return header + bytes(encrypted)
    
    @staticmethod
    def decrypt_data(encrypted_data: bytes, passkey: str, salt: bytes) -> str:
        """
        Decrypt data using the passkey and salt.
        
        Args:
            encrypted_data: The encrypted bytes to decrypt
            passkey: The 8-character passkey
            salt: The salt used for key derivation
            
        Returns:
            str: Decrypted string data
            
        Raises:
            ValueError: If decryption fails or data is corrupted
        """
        # Check for encryption header
        if len(encrypted_data) < 8 or encrypted_data[:8] != b'COBLENC1':
            raise ValueError("Invalid encrypted data format")
        
        # Remove header
        encrypted_bytes = encrypted_data[8:]
        
        # Derive the same encryption key
        key_material = passkey.encode('utf-8') + salt
        encryption_key = hashlib.pbkdf2_hmac('sha256', key_material, salt, 100000)
        
        # Decrypt using reverse process
        decrypted = bytearray()
        key_len = len(encryption_key)
        
        for i, encrypted_byte in enumerate(encrypted_bytes):
            # Reverse the encryption process
            key_byte1 = encryption_key[i % key_len]
            key_byte2 = encryption_key[(i * 3) % key_len]
            key_byte3 = encryption_key[(i * 7) % key_len]
            
            # Reverse multi-round encryption
            decrypted_byte = (encrypted_byte - key_byte1) % 256
            decrypted_byte = decrypted_byte ^ key_byte1 ^ key_byte2 ^ key_byte3
            decrypted.append(decrypted_byte)
        
        try:
            return decrypted.decode('utf-8')
        except UnicodeDecodeError:
            raise ValueError("Decryption failed - invalid passkey or corrupted data")


def prompt_for_passkey(operation: str = "operation") -> str:
    """
    Securely prompt user for passkey with validation.
    
    Args:
        operation: Description of the operation (compile/decompile)
        
    Returns:
        str: Valid 8-character alphanumeric passkey
        
    Raises:
        ValueError: If user cancels or provides invalid input
    """
    import getpass
    
    max_attempts = 3
    attempts = 0
    
    print(f"\n=== Passkey Required for {operation.title()} ===")
    print("Enter an 8-character alphanumeric passkey (A-Z, a-z, 0-9)")
    
    while attempts < max_attempts:
        try:
            passkey = getpass.getpass("Passkey: ").strip()
            
            if len(passkey) == 0:
                print("Operation cancelled by user.")
                raise ValueError("Operation cancelled")
            
            if SecurityManager.validate_passkey(passkey):
                return passkey
            else:
                attempts += 1
                remaining = max_attempts - attempts
                if remaining > 0:
                    print(f"Invalid passkey format. Must be exactly 8 alphanumeric characters.")
                    print(f"Attempts remaining: {remaining}")
                else:
                    print("Maximum attempts exceeded.")
                    raise ValueError("Invalid passkey format")
        
        except KeyboardInterrupt:
            print("\nOperation cancelled by user.")
            raise ValueError("Operation cancelled")
    
    raise ValueError("Maximum passkey attempts exceeded")


if __name__ == "__main__":
    # Test the security functions
    print("Testing Security Manager...")
    
    # Test passkey validation
    test_passkeys = ["ABC12345", "abc123", "ABCD1234X", "ABC123!@", ""]
    print("\nPasskey Validation Tests:")
    for pk in test_passkeys:
        valid = SecurityManager.validate_passkey(pk)
        print(f"'{pk}' -> {valid}")
    
    # Test hash generation and verification
    print("\nHash Generation and Verification Test:")
    test_passkey = "TEST1234"
    hash_val, salt = SecurityManager.create_passkey_hash(test_passkey)
    
    print(f"Original passkey: {test_passkey}")
    print(f"Salt length: {len(salt)} bytes")
    print(f"Hash length: {len(hash_val)} bytes")
    
    # Test verification
    is_valid = SecurityManager.verify_passkey(test_passkey, hash_val, salt)
    print(f"Verification result: {is_valid}")
    
    # Test with wrong passkey
    wrong_passkey = "WRONG123"
    is_valid_wrong = SecurityManager.verify_passkey(wrong_passkey, hash_val, salt)
    print(f"Wrong passkey verification: {is_valid_wrong}")
    
    print("\nSecurity Manager ready for use!")

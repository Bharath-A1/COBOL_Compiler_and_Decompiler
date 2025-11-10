"""
Load module format handler for COBOL compiler.
Manages the binary format with embedded hash metadata and encryption.
"""

import struct
import json
import datetime
from typing import Dict, Any, Tuple, Optional
from pathlib import Path
from .security import SecurityManager


class LoadModuleFormat:
    """Handles the custom load module format with embedded security metadata."""
    
    # Load module format constants
    MAGIC_NUMBER = b'COBLLOAD'  # 8 bytes magic number
    VERSION = 1
    HEADER_SIZE = 144  # Fixed header size in bytes (increased for new fields)
    
    # Struct formats for binary data
    HEADER_FORMAT = '<8sHHI32s32sIII16s'  # Little-endian format
    
    def __init__(self):
        """Initialize load module handler."""
        self.magic = self.MAGIC_NUMBER
        self.version = self.VERSION
    
    def create_load_module(self, 
                          source_code: str,
                          compiled_data: Dict[str, Any],
                          passkey_hash: bytes,
                          salt: bytes,
                          passkey: str,
                          source_filename: str = "unknown.cob") -> bytes:
        """
        Create a load module with embedded hash and encrypted source code.
        
        Args:
            source_code: Original COBOL source code
            compiled_data: Compiled intermediate representation
            passkey_hash: SHA-256 hash of passkey
            salt: Salt used for hashing
            passkey: Original passkey for encryption
            source_filename: Original source file name
            
        Returns:
            bytes: Complete load module binary data
        """
        # Create metadata
        metadata = {
            'source_filename': source_filename,
            'compile_time': datetime.datetime.now().isoformat(),
            'compiler_version': '1.0',
            'source_lines': len(source_code.splitlines()),
            'hash_algorithm': 'SHA-256',
            'encrypted': True
        }
        
        # Serialize and encrypt all sections
        metadata_json = json.dumps(metadata, indent=None).encode('utf-8')
        encrypted_metadata = SecurityManager.encrypt_data(metadata_json.decode('utf-8'), passkey, salt)

        encrypted_source = SecurityManager.encrypt_data(source_code, passkey, salt)

        compiled_json = json.dumps(compiled_data, indent=None).encode('utf-8')
        encrypted_compiled = SecurityManager.encrypt_data(compiled_json.decode('utf-8'), passkey, salt)

        # Calculate sizes
        metadata_size = len(encrypted_metadata)
        source_size = len(encrypted_source)
        compiled_size = len(encrypted_compiled)

        # Create header
        header = self._create_header(
            passkey_hash=passkey_hash,
            salt=salt,
            metadata_size=metadata_size,
            source_size=source_size,
            compiled_size=compiled_size
        )

        # Combine all sections (all encrypted)
        load_module = header + encrypted_metadata + encrypted_source + encrypted_compiled

        return load_module
    
    def _create_header(self, 
                      passkey_hash: bytes, 
                      salt: bytes, 
                      metadata_size: int,
                      source_size: int,
                      compiled_size: int) -> bytes:
        """
        Create the binary header for the load module.
        
        Args:
            passkey_hash: 32-byte SHA-256 hash
            salt: 32-byte salt
            metadata_size: Size of metadata section
            source_size: Size of source code section
            compiled_size: Size of compiled data section
            
        Returns:
            bytes: Fixed-size binary header
        """
        # Calculate total size (header + all sections)
        total_size = self.HEADER_SIZE + metadata_size + source_size + compiled_size
        
        # Pack header data
        header_data = struct.pack(
            self.HEADER_FORMAT,
            self.magic,                    # 8 bytes: magic number
            self.version,                  # 2 bytes: version
            0,                            # 2 bytes: flags (reserved)
            total_size,                   # 4 bytes: total file size
            passkey_hash,                 # 32 bytes: SHA-256 hash
            salt,                         # 32 bytes: salt
            metadata_size,                # 4 bytes: metadata section size
            source_size,                  # 4 bytes: source section size
            compiled_size,                # 4 bytes: compiled section size
            b'\x00' * 16                  # 16 bytes: reserved space
        )
        
        # Pad to fixed header size
        padding_needed = self.HEADER_SIZE - len(header_data)
        if padding_needed > 0:
            header_data += b'\x00' * padding_needed
        
        return header_data
    
    def parse_load_module(self, load_module_data: bytes, passkey: str) -> Dict[str, Any]:
        """
        Parse a load module and extract all sections (without decryption).
        
        Args:
            load_module_data: Binary load module data
            
        Returns:
            Dict containing parsed sections
            
        Raises:
            ValueError: If load module format is invalid
        """
        if len(load_module_data) < self.HEADER_SIZE:
            raise ValueError("Invalid load module: too small")
        
        # Parse header
        header_info = self._parse_header(load_module_data[:self.HEADER_SIZE])
        
        # Validate magic number and version
        if header_info['magic'] != self.MAGIC_NUMBER:
            raise ValueError("Invalid load module: bad magic number")
        
        if header_info['version'] != self.VERSION:
            raise ValueError(f"Unsupported load module version: {header_info['version']}")
        
        # Extract sections based on header info
        offset = self.HEADER_SIZE
        
        # Metadata section (encrypted)
        metadata_end = offset + header_info['metadata_size']
        encrypted_metadata = load_module_data[offset:metadata_end]
        metadata_json = SecurityManager.decrypt_data(encrypted_metadata, passkey, header_info['salt'])
        metadata = json.loads(metadata_json)

        # Source code section (encrypted)
        offset = metadata_end
        source_end = offset + header_info['source_size']
        encrypted_source = load_module_data[offset:source_end]

        # Compiled data section (encrypted)
        offset = source_end
        compiled_end = offset + header_info['compiled_size']
        encrypted_compiled = load_module_data[offset:compiled_end]
        compiled_json = SecurityManager.decrypt_data(encrypted_compiled, passkey, header_info['salt'])
        compiled_data = json.loads(compiled_json)

        return {
            'header': header_info,
            'metadata': metadata,
            'encrypted_source': encrypted_source,
            'compiled_data': compiled_data
        }
    
    def parse_and_decrypt_load_module(self, load_module_data: bytes, passkey: str) -> Dict[str, Any]:
        """
        Parse a load module and decrypt the source code.
        
        Args:
            load_module_data: Binary load module data
            passkey: Passkey for decryption
            
        Returns:
            Dict containing parsed sections with decrypted source code
            
        Raises:
            ValueError: If load module format is invalid or decryption fails
        """
        # Parse and decrypt all sections
        parsed = self.parse_load_module(load_module_data, passkey)

        # Decrypt source code (already encrypted, just for clarity)
        try:
            source_code = SecurityManager.decrypt_data(
                parsed['encrypted_source'], 
                passkey, 
                parsed['header']['salt']
            )
            parsed['source_code'] = source_code
        except Exception as e:
            raise ValueError(f"Decryption failed: {str(e)}")

        return parsed
    
    def _parse_header(self, header_data: bytes) -> Dict[str, Any]:
        """
        Parse the binary header.
        
        Args:
            header_data: Raw header bytes
            
        Returns:
            Dict containing header fields
        """
        unpacked = struct.unpack(self.HEADER_FORMAT, header_data[:struct.calcsize(self.HEADER_FORMAT)])
        
        return {
            'magic': unpacked[0],
            'version': unpacked[1],
            'flags': unpacked[2],
            'total_size': unpacked[3],
            'passkey_hash': unpacked[4],
            'salt': unpacked[5],
            'metadata_size': unpacked[6],
            'source_size': unpacked[7],
            'compiled_size': unpacked[8],
            'reserved': unpacked[9]
        }
    
    def extract_security_data(self, load_module_data: bytes) -> Tuple[bytes, bytes]:
        """
        Extract only the security data (hash and salt) from load module.
        
        Args:
            load_module_data: Binary load module data
            
        Returns:
            Tuple[bytes, bytes]: (passkey_hash, salt)
            
        Raises:
            ValueError: If load module format is invalid
        """
        if len(load_module_data) < self.HEADER_SIZE:
            raise ValueError("Invalid load module: too small")
        
        header_info = self._parse_header(load_module_data[:self.HEADER_SIZE])
        
        if header_info['magic'] != self.MAGIC_NUMBER:
            raise ValueError("Invalid load module: bad magic number")
        
        return header_info['passkey_hash'], header_info['salt']
    
    def get_module_info(self, load_module_data: bytes, passkey: str) -> Dict[str, Any]:
        """Get basic information about a load module with passkey verification"""
        try:
            parsed = self.parse_load_module(load_module_data, passkey)
            return {
                'valid': True,
                'version': parsed['header']['version'],
                'size': parsed['header']['total_size'],
                'source_filename': parsed['metadata'].get('source_filename', 'unknown'),
                'compile_time': parsed['metadata'].get('compile_time', 'unknown'),
                'source_lines': parsed['metadata'].get('source_lines', 0),
                'hash_algorithm': 'SHA-256',
                'encrypted': parsed['metadata'].get('encrypted', False)
            }
        except Exception as e:
            return {
                'valid': False,
                'error': str(e)
            }


def save_load_module(load_module_data: bytes, output_path: str) -> None:
    # Save load module to file
    output_file = Path(output_path)
    output_file.parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_file, 'wb') as f:
        f.write(load_module_data)


def load_load_module(input_path: str) -> bytes:
    # Load load module from file
    input_file = Path(input_path)
    if not input_file.exists():
        raise FileNotFoundError(f"Load module not found: {input_path}")
    with open(input_file, 'rb') as f:
        return f.read()
        return f.read()




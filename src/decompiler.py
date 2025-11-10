"""
COBOL Decompiler with Passkey Verification
Decompiles protected load modules back to COBOL source code.
"""

import os
import sys
from pathlib import Path
from typing import Dict, Any, Optional

# Add src to path for imports
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from src.security import SecurityManager, prompt_for_passkey
from src.load_module import LoadModuleFormat, load_load_module


class DecompilationError(Exception):
    """Custom exception for decompilation errors"""
    pass


class COBOLDecompiler:
    """COBOL Decompiler with passkey verification"""
    
    def __init__(self):
        """Initialize the decompiler."""
        self.security_manager = SecurityManager()
        self.load_module_handler = LoadModuleFormat()
        
        # Decompiler statistics
        self.stats = {
            'load_module_size': 0,
            'decompile_time': 0,
            'source_lines_recovered': 0,
            'verification_attempts': 0
        }
    
    def decompile_file(self, input_path: str, output_path: str, passkey: Optional[str] = None) -> Dict[str, Any]:
        """
        Decompile a protected load module to COBOL source code.
        
        Args:
            input_path: Path to load module file
            output_path: Path for output COBOL source file
            passkey: Optional passkey (will prompt if not provided)
            
        Returns:
            Dict containing decompilation results
            
        Raises:
            DecompilationError: If decompilation fails
            FileNotFoundError: If load module doesn't exist
        """
        try:
            # Load the load module
            load_module_data = load_load_module(input_path)
            self.stats['load_module_size'] = len(load_module_data)
            
            # Get passkey
            if passkey is None:
                passkey = prompt_for_passkey("decompilation")
            
            # Decompile load module
            result = self.decompile_load_module(load_module_data, passkey)
            
            # Save source code
            self._save_source_file(result['source_code'], output_path)
            
            # Update result with file paths
            result.update({
                'input_file': input_path,
                'output_file': output_path,
                'source_file_size': len(result['source_code'].encode('utf-8'))
            })
            
            return result
            
        except Exception as e:
            raise DecompilationError(f"Decompilation failed: {e}")
    
    def decompile_load_module(self, load_module_data: bytes, passkey: str) -> Dict[str, Any]:
        """
        Decompile a protected load module with passkey verification.
        
        Args:
            load_module_data: Binary load module data
            passkey: 8-character alphanumeric passkey
            
        Returns:
            Dict containing decompilation results
            
        Raises:
            DecompilationError: If decompilation fails
        """
        import time
        start_time = time.time()
        
        try:
            # Step 1: Extract security data
            print("Step 1: Extracting security metadata...")
            stored_hash, salt = self.load_module_handler.extract_security_data(load_module_data)
            print("Security metadata extracted successfully")
            
            # Step 2: Verify passkey
            print("Step 2: Verifying passkey...")
            self.stats['verification_attempts'] += 1
            
            if not self.security_manager.verify_passkey(passkey, stored_hash, salt):
                raise DecompilationError("Invalid passkey. Access denied.")
            
            print("Passkey verified successfully")
            
            # Step 3: Parse load module and decrypt source
            print("Step 3: Parsing load module...")
            parsed_module = self.load_module_handler.parse_and_decrypt_load_module(load_module_data, passkey)
            print("Load module parsed successfully")
            
            # Step 4: Reconstruct source code
            print("Step 4: Reconstructing COBOL source code...")
            source_code = self._reconstruct_source_code(parsed_module)
            
            # Step 5: Validate reconstructed code
            print("Step 5: Validating reconstructed code...")
            validation_result = self._validate_source_code(source_code, parsed_module)
            
            # Update statistics
            end_time = time.time()
            self.stats.update({
                'decompile_time': end_time - start_time,
                'source_lines_recovered': len(source_code.splitlines())
            })
            
            print(f"Decompilation completed successfully!")
            print(f"Source code lines recovered: {len(source_code.splitlines())}")
            
            return {
                'success': True,
                'source_code': source_code,
                'metadata': parsed_module['metadata'],
                'validation': validation_result,
                'statistics': self.stats.copy(),
                'original_info': {
                    'source_filename': parsed_module['metadata'].get('source_filename', 'unknown'),
                    'compile_time': parsed_module['metadata'].get('compile_time', 'unknown'),
                    'compiler_version': parsed_module['metadata'].get('compiler_version', 'unknown')
                }
            }
            
        except DecompilationError:
            raise  # Re-raise decompilation errors
        except Exception as e:
            raise DecompilationError(f"Internal decompiler error: {e}")
    
    def _reconstruct_source_code(self, parsed_module: Dict[str, Any]) -> str:
        """
        Reconstruct COBOL source code from parsed load module.
        
        Args:
            parsed_module: Parsed load module data
            
        Returns:
            str: Reconstructed COBOL source code
        """
        # Try to use original source code if available
        if 'source_code' in parsed_module:
            print("Using original source code from load module")
            return parsed_module['source_code']
        
        # Fallback: reconstruct from intermediate representation
        print("Reconstructing from intermediate representation")
        compiled_data = parsed_module['compiled_data']
        
        return self._generate_cobol_from_ir(compiled_data)
    
    def _generate_cobol_from_ir(self, ir_data: Dict[str, Any]) -> str:
        """
        Generate COBOL source code from intermediate representation.
        
        Args:
            ir_data: Intermediate representation data
            
        Returns:
            str: Generated COBOL source code
        """
        lines = []
        
        # Generate IDENTIFICATION DIVISION
        lines.append("       IDENTIFICATION DIVISION.")
        
        program_id = ir_data.get('program_id', 'RECOVERED-PROGRAM')
        lines.append(f"       PROGRAM-ID. {program_id}.")
        
        if 'identification' in ir_data and ir_data['identification'].get('author'):
            lines.append(f"       AUTHOR. {ir_data['identification']['author']}.")
        
        lines.append("")
        
        # Generate DATA DIVISION if symbols exist
        if 'symbol_table' in ir_data and ir_data['symbol_table']:
            lines.append("       DATA DIVISION.")
            lines.append("       WORKING-STORAGE SECTION.")
            
            # Sort symbols by level and name
            symbols = ir_data['symbol_table']
            sorted_symbols = sorted(symbols.items(), key=lambda x: (x[1].get('level', 1), x[0]))
            
            for name, symbol in sorted_symbols:
                if symbol.get('type') == 'variable':
                    level = symbol.get('level', 1)
                    picture = symbol.get('picture', 'X')
                    value = symbol.get('value', '')
                    
                    line = f"       {level:02d} {name}"
                    if picture:
                        line += f" PIC {picture}"
                    if value:
                        line += f" VALUE {value}"
                    line += "."
                    
                    lines.append(line)
            
            lines.append("")
        
        # Generate PROCEDURE DIVISION
        lines.append("       PROCEDURE DIVISION.")
        
        if 'instructions' in ir_data:
            lines.append("       MAIN-LOGIC.")
            
            for instruction in ir_data['instructions']:
                opcode = instruction.get('opcode', 'UNKNOWN')
                
                if opcode == 'DISPLAY':
                    operands = instruction.get('operands', [])
                    if operands:
                        operand_str = ' '.join(str(op) for op in operands)
                        lines.append(f"           DISPLAY {operand_str}.")
                
                elif opcode == 'MOVE':
                    source = instruction.get('source', '')
                    target = instruction.get('target', '')
                    lines.append(f"           MOVE {source} TO {target}.")
                
                elif opcode == 'ACCEPT':
                    variable = instruction.get('variable', '')
                    lines.append(f"           ACCEPT {variable}.")
                
                elif opcode == 'STOP':
                    lines.append("           STOP RUN.")
        
        return '\n'.join(lines)
    
    def _validate_source_code(self, source_code: str, parsed_module: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate reconstructed source code.
        
        Args:
            source_code: Reconstructed source code
            parsed_module: Original parsed module data
            
        Returns:
            Dict: Validation results
        """
        validation = {
            'valid': True,
            'warnings': [],
            'errors': [],
            'statistics': {
                'lines': len(source_code.splitlines()),
                'characters': len(source_code),
                'divisions_found': 0
            }
        }
        
        # Check for required divisions
        divisions = ['IDENTIFICATION DIVISION', 'PROCEDURE DIVISION']
        for division in divisions:
            if division in source_code:
                validation['statistics']['divisions_found'] += 1
            else:
                validation['warnings'].append(f"Missing {division}")
        
        # Check for PROGRAM-ID
        if 'PROGRAM-ID' not in source_code:
            validation['warnings'].append("Missing PROGRAM-ID")
        
        # Check for proper termination
        if 'STOP RUN' not in source_code:
            validation['warnings'].append("Missing STOP RUN statement")
        
        # Compare with original metadata
        original_lines = parsed_module['metadata'].get('source_lines', 0)
        recovered_lines = validation['statistics']['lines']
        
        if original_lines > 0:
            recovery_ratio = recovered_lines / original_lines
            validation['statistics']['recovery_ratio'] = recovery_ratio
            
            if recovery_ratio < 0.8:
                validation['warnings'].append(f"Low recovery ratio: {recovery_ratio:.2%}")
        
        return validation
    
    def _save_source_file(self, source_code: str, output_path: str) -> None:
        """
        Save reconstructed source code to file.
        
        Args:
            source_code: COBOL source code
            output_path: Output file path
        """
        output_file = Path(output_path)
        output_file.parent.mkdir(parents=True, exist_ok=True)
        
        try:
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(source_code)
        except IOError as e:
            raise DecompilationError(f"Error saving source file: {e}")
    
    def verify_load_module(self, load_module_data: bytes, passkey: str) -> Dict[str, Any]:
        """
        Verify load module without full decompilation.
        
        Args:
            load_module_data: Binary load module data
            passkey: 8-character alphanumeric passkey
            
        Returns:
            Dict: Verification results
        """
        try:
            # Extract security data
            stored_hash, salt = self.load_module_handler.extract_security_data(load_module_data)
            
            # Verify passkey
            is_valid = self.security_manager.verify_passkey(passkey, stored_hash, salt)
            
            # Get module info - only if passkey is valid
            if is_valid:
                module_info = self.load_module_handler.get_module_info(load_module_data, passkey)
            else:
                # Basic info without full parsing
                module_info = {
                    'valid': False,
                    'error': 'Invalid passkey - cannot access module info',
                    'size': len(load_module_data)
                }
            
            return {
                'passkey_valid': is_valid,
                'module_info': module_info,
                'security_verified': is_valid and module_info.get('valid', False)
            }
            
        except Exception as e:
            return {
                'passkey_valid': False,
                'module_info': {'valid': False, 'error': str(e)},
                'security_verified': False
            }
    
    def get_decompiler_info(self) -> Dict[str, Any]:
        """
        Get decompiler information and statistics.
        
        Returns:
            Dict: Decompiler information
        """
        return {
            'name': 'COBOL Decompiler with Passkey Verification',
            'version': '1.0',
            'author': 'M.Tech Student',
            'features': [
                'Load module parsing',
                'Passkey verification',
                'Source code reconstruction',
                'SHA-256 security validation',
                'Code validation',
                'Metadata recovery'
            ],
            'security': SecurityManager.get_hash_info(),
            'last_decompilation_stats': self.stats
        }


def main():
    """Command-line interface for the decompiler."""
    import argparse
    
    parser = argparse.ArgumentParser(description='COBOL Decompiler with Passkey Verification')
    parser.add_argument('input', help='Input load module file')
    parser.add_argument('output', help='Output COBOL source file')
    parser.add_argument('--passkey', help='8-character alphanumeric passkey (will prompt if not provided)')
    parser.add_argument('--verify-only', action='store_true', help='Only verify passkey without decompiling')
    parser.add_argument('--info', action='store_true', help='Show decompiler information')
    parser.add_argument('--verbose', '-v', action='store_true', help='Verbose output')
    
    args = parser.parse_args()
    
    decompiler = COBOLDecompiler()
    
    if args.info:
        info = decompiler.get_decompiler_info()
        print(f"\n{info['name']} v{info['version']}")
        print(f"Author: {info['author']}")
        print(f"\nFeatures:")
        for feature in info['features']:
            print(f"  - {feature}")
        print(f"\nSecurity: {info['security']['algorithm']} with {info['security']['salt_length']}-byte salt")
        return
    
    try:
        print(f"COBOL Decompiler v1.0 - M.Tech Project")
        print(f"Input:  {args.input}")
        
        # Load module for verification
        load_module_data = load_load_module(args.input)
        
        if args.verify_only:
            passkey = args.passkey or prompt_for_passkey("verification")
            result = decompiler.verify_load_module(load_module_data, passkey)
            
            print(f"\n=== Verification Results ===")
            print(f"Passkey valid: {result['passkey_valid']}")
            print(f"Module valid: {result['module_info']['valid']}")
            print(f"Security verified: {result['security_verified']}")
            
            if result['module_info']['valid']:
                info = result['module_info']
                print(f"Original file: {info['source_filename']}")
                print(f"Compile time: {info['compile_time']}")
                print(f"Source lines: {info['source_lines']}")
            
            return
        
        print(f"Output: {args.output}")
        print()
        
        result = decompiler.decompile_file(args.input, args.output, args.passkey)
        
        print(f"\n=== Decompilation Successful ===")
        print(f"Source file created: {args.output}")
        print(f"Source file size: {result['source_file_size']} bytes")
        print(f"Decompilation time: {result['statistics']['decompile_time']:.3f} seconds")
        print(f"Source lines recovered: {result['statistics']['source_lines_recovered']}")
        
        if args.verbose:
            print(f"\n=== Original Information ===")
            print(f"Original filename: {result['original_info']['source_filename']}")
            print(f"Compile time: {result['original_info']['compile_time']}")
            print(f"Compiler version: {result['original_info']['compiler_version']}")
            
            validation = result['validation']
            print(f"\n=== Validation Results ===")
            print(f"Valid: {validation['valid']}")
            print(f"Divisions found: {validation['statistics']['divisions_found']}")
            
            if validation['warnings']:
                print(f"Warnings:")
                for warning in validation['warnings']:
                    print(f"  - {warning}")
    
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()

"""
COBOL Compiler with Passkey Protection
Compiles COBOL source code to protected load modules.
"""

import os
import sys
from pathlib import Path
from typing import Dict, Any, Optional, List

# Add src to path for imports
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from src.lexer import COBOLLexer, tokenize_file
from src.parser import COBOLParser, parse_cobol, ast_to_dict, ParseError
from src.security import SecurityManager, prompt_for_passkey
from src.load_module import LoadModuleFormat, save_load_module


class CompilationError(Exception):
    """Custom exception for compilation errors"""
    pass


class COBOLCompiler:
    """COBOL Compiler with passkey protection"""
    
    def __init__(self):
        """Initialize the compiler."""
        self.lexer = COBOLLexer()
        self.security_manager = SecurityManager()
        self.load_module_handler = LoadModuleFormat()
        
        # Compiler statistics
        self.stats = {
            'tokens_generated': 0,
            'ast_nodes': 0,
            'compile_time': 0,
            'source_lines': 0
        }
    
    def compile_file(self, input_path: str, output_path: str, passkey: Optional[str] = None) -> Dict[str, Any]:
        """
        Compile a COBOL source file to a protected load module.
        
        Args:
            input_path: Path to COBOL source file
            output_path: Path for output load module
            passkey: Optional passkey (will prompt if not provided)
            
        Returns:
            Dict containing compilation results
            
        Raises:
            CompilationError: If compilation fails
            FileNotFoundError: If source file doesn't exist
        """
        try:
            # Read source file
            source_code = self._read_source_file(input_path)
            
            # Get passkey
            if passkey is None:
                passkey = prompt_for_passkey("compilation")
            
            # Compile source code
            result = self.compile_source(source_code, passkey, Path(input_path).name)
            
            # Save load module
            save_load_module(result['load_module'], output_path)
            
            # Update result with file paths
            result.update({
                'input_file': input_path,
                'output_file': output_path,
                'load_module_size': len(result['load_module'])
            })
            
            return result
            
        except Exception as e:
            raise CompilationError(f"Compilation failed: {e}")
    
    def compile_source(self, source_code: str, passkey: str, source_filename: str = "source.cob") -> Dict[str, Any]:
        """
        Compile COBOL source code to a protected load module.
        
        Args:
            source_code: COBOL source code
            passkey: 8-character alphanumeric passkey
            source_filename: Name of source file
            
        Returns:
            Dict containing compilation results
            
        Raises:
            CompilationError: If compilation fails
        """
        import time
        start_time = time.time()
        
        try:
            # Step 1: Lexical Analysis
            print("Step 1: Performing lexical analysis...")
            tokens = self.lexer.tokenize(source_code)
            self.stats['tokens_generated'] = len(tokens)
            print(f"Generated {len(tokens)} tokens")
            
            # Step 2: Syntax Analysis
            print("Step 2: Performing syntax analysis...")
            parser = COBOLParser(tokens)
            ast = parser.parse()
            print(f"Generated AST for program: {ast.program_id}")
            
            # Step 3: Generate Intermediate Representation
            print("Step 3: Generating intermediate representation...")
            ir = self._generate_intermediate_representation(ast)
            
            # Step 4: Create passkey hash
            print("Step 4: Generating security hash...")
            hash_value, salt = self.security_manager.create_passkey_hash(passkey)
            print("Security hash generated successfully")
            
            # Step 5: Create load module
            print("Step 5: Creating protected load module...")
            load_module = self.load_module_handler.create_load_module(
                source_code=source_code,
                compiled_data=ir,
                passkey_hash=hash_value,
                salt=salt,
                passkey=passkey,
                source_filename=source_filename
            )
            
            # Update statistics
            end_time = time.time()
            self.stats.update({
                'compile_time': end_time - start_time,
                'source_lines': len(source_code.splitlines()),
                'ast_nodes': self._count_ast_nodes(ast)
            })
            
            print(f"Compilation completed successfully!")
            print(f"Load module size: {len(load_module)} bytes")
            
            return {
                'success': True,
                'ast': ast,
                'tokens': tokens,
                'intermediate_representation': ir,
                'load_module': load_module,
                'statistics': self.stats.copy(),
                'security_info': {
                    'hash_algorithm': 'SHA-256',
                    'salt_length': len(salt),
                    'hash_length': len(hash_value)
                }
            }
            
        except ParseError as e:
            raise CompilationError(f"Syntax error: {e}")
        except ValueError as e:
            raise CompilationError(f"Security error: {e}")
        except Exception as e:
            raise CompilationError(f"Internal compiler error: {e}")
    
    def _read_source_file(self, input_path: str) -> str:
        """
        Read COBOL source file.
        
        Args:
            input_path: Path to source file
            
        Returns:
            str: Source code content
            
        Raises:
            FileNotFoundError: If file doesn't exist
            IOError: If file can't be read
        """
        input_file = Path(input_path)
        
        if not input_file.exists():
            raise FileNotFoundError(f"Source file not found: {input_path}")
        
        try:
            with open(input_file, 'r', encoding='utf-8') as f:
                return f.read()
        except IOError as e:
            raise IOError(f"Error reading source file: {e}")
    
    def _generate_intermediate_representation(self, ast) -> Dict[str, Any]:
        """
        Generate intermediate representation from AST.
        
        Args:
            ast: Abstract Syntax Tree
            
        Returns:
            Dict: Intermediate representation
        """
        # Convert AST to serializable dictionary
        ir = ast_to_dict(ast)
        
        # Add compiler metadata
        ir['compiler_metadata'] = {
            'version': '1.0',
            'target': 'load_module',
            'optimization_level': 0,
            'debug_info': True
        }
        
        # Generate symbol table
        ir['symbol_table'] = self._generate_symbol_table(ast)
        
        # Generate instruction sequence
        ir['instructions'] = self._generate_instructions(ast)
        
        return ir
    
    def _generate_symbol_table(self, ast) -> Dict[str, Any]:
        """
        Generate symbol table from AST.
        
        Args:
            ast: Abstract Syntax Tree
            
        Returns:
            Dict: Symbol table
        """
        symbols = {}
        
        if ast.data and ast.data.working_storage:
            for data_item in ast.data.working_storage:
                symbols[data_item.name] = {
                    'type': 'variable',
                    'level': data_item.level,
                    'picture': data_item.picture,
                    'value': data_item.value,
                    'line': data_item.line
                }
        
        return symbols
    
    def _generate_instructions(self, ast) -> List[Dict[str, Any]]:
        """
        Generate instruction sequence from AST.
        
        Args:
            ast: Abstract Syntax Tree
            
        Returns:
            List: Instruction sequence
        """
        instructions = []
        
        if ast.procedure and ast.procedure.statements:
            for stmt in ast.procedure.statements:
                if stmt.type == 'display_statement':
                    instructions.append({
                        'opcode': 'DISPLAY',
                        'operands': stmt.expressions,
                        'line': stmt.line
                    })
                elif stmt.type == 'move_statement':
                    instructions.append({
                        'opcode': 'MOVE',
                        'source': stmt.source,
                        'target': stmt.target,
                        'line': stmt.line
                    })
                elif stmt.type == 'accept_statement':
                    instructions.append({
                        'opcode': 'ACCEPT',
                        'variable': stmt.variable,
                        'line': stmt.line
                    })
                elif stmt.type == 'stop_statement':
                    instructions.append({
                        'opcode': 'STOP',
                        'line': stmt.line
                    })
        
        return instructions
    
    def _count_ast_nodes(self, node) -> int:
        """
        Count total AST nodes recursively.
        
        Args:
            node: AST node
            
        Returns:
            int: Total node count
        """
        count = 1  # Count current node
        
        for attr_name in dir(node):
            if attr_name.startswith('_'):
                continue
            
            attr_value = getattr(node, attr_name)
            
            if hasattr(attr_value, 'type'):  # AST node
                count += self._count_ast_nodes(attr_value)
            elif isinstance(attr_value, list):
                for item in attr_value:
                    if hasattr(item, 'type'):  # AST node
                        count += self._count_ast_nodes(item)
        
        return count
    
    def get_compiler_info(self) -> Dict[str, Any]:
        """
        Get compiler information and statistics.
        
        Returns:
            Dict: Compiler information
        """
        return {
            'name': 'COBOL Compiler with Passkey Protection',
            'version': '1.0',
            'author': 'M.Tech Student',
            'features': [
                'COBOL lexical analysis',
                'Syntax parsing',
                'AST generation',
                'Intermediate representation',
                'Passkey protection',
                'SHA-256 security',
                'Custom load module format'
            ],
            'supported_divisions': [
                'IDENTIFICATION',
                'DATA (WORKING-STORAGE)',
                'PROCEDURE'
            ],
            'supported_statements': [
                'DISPLAY',
                'MOVE',
                'ACCEPT',
                'STOP RUN'
            ],
            'security': SecurityManager.get_hash_info(),
            'last_compilation_stats': self.stats
        }


def main():
    """Command-line interface for the compiler."""
    import argparse
    
    parser = argparse.ArgumentParser(description='COBOL Compiler with Passkey Protection')
    parser.add_argument('input', help='Input COBOL source file')
    parser.add_argument('output', help='Output load module file')
    parser.add_argument('--passkey', help='8-character alphanumeric passkey (will prompt if not provided)')
    parser.add_argument('--info', action='store_true', help='Show compiler information')
    parser.add_argument('--verbose', '-v', action='store_true', help='Verbose output')
    
    args = parser.parse_args()
    
    compiler = COBOLCompiler()
    
    if args.info:
        info = compiler.get_compiler_info()
        print(f"\n{info['name']} v{info['version']}")
        print(f"Author: {info['author']}")
        print(f"\nFeatures:")
        for feature in info['features']:
            print(f"  - {feature}")
        print(f"\nSecurity: {info['security']['algorithm']} with {info['security']['salt_length']}-byte salt")
        return
    
    try:
        print(f"COBOL Compiler v1.0 - M.Tech Project")
        print(f"Input:  {args.input}")
        print(f"Output: {args.output}")
        print()
        
        result = compiler.compile_file(args.input, args.output, args.passkey)
        
        print(f"\n=== Compilation Successful ===")
        print(f"Load module created: {args.output}")
        print(f"Load module size: {result['load_module_size']} bytes")
        print(f"Compilation time: {result['statistics']['compile_time']:.3f} seconds")
        print(f"Source lines: {result['statistics']['source_lines']}")
        print(f"Tokens generated: {result['statistics']['tokens_generated']}")
        print(f"AST nodes: {result['statistics']['ast_nodes']}")
        
        if args.verbose:
            print(f"\n=== Detailed Information ===")
            print(f"Program ID: {result['ast'].program_id}")
            if result['ast'].data:
                print(f"Data items: {len(result['ast'].data.working_storage)}")
            if result['ast'].procedure:
                print(f"Statements: {len(result['ast'].procedure.statements)}")
    
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()

"""
COBOL Compiler and Decompiler - Main CLI Interface
Unified command-line interface for compilation and decompilation with passkey protection.
"""

import sys
import os
import argparse
from pathlib import Path

# Add src to path for imports
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from src.compiler import COBOLCompiler, CompilationError
from src.decompiler import COBOLDecompiler, DecompilationError
from src.security import SecurityManager
from src.load_module import LoadModuleFormat


def print_banner():
    """Print application banner."""
    print("=" * 60)
    print("   COBOL Compiler & Decompiler with Passkey Protection")
    print("             M.Tech Final Year Project")
    print("=" * 60)


def compile_command(args):
    """Handle compile command."""
    try:
        compiler = COBOLCompiler()
        
        print("\n>>> COMPILATION MODE <<<")
        result = compiler.compile_file(args.input, args.output, args.passkey)
        
        print(f"\n[+] Compilation completed successfully!")
        print(f"  Input:  {result['input_file']}")
        print(f"  Output: {result['output_file']}")
        print(f"  Size:   {result['load_module_size']} bytes")
        print(f"  Time:   {result['statistics']['compile_time']:.3f} seconds")
        
        if args.verbose:
            stats = result['statistics']
            print(f"\n[*] Detailed Statistics:")
            print(f"  Source lines:    {stats['source_lines']}")
            print(f"  Tokens:          {stats['tokens_generated']}")
            print(f"  AST nodes:       {stats['ast_nodes']}")
            print(f"  Program ID:      {result['ast'].program_id}")
        
        print(f"\n[*] Security: SHA-256 hash embedded in load module")
        
    except Exception as e:
        print(f"\n[-] Compilation failed: {e}")
        sys.exit(1)


def decompile_command(args):
    """Handle decompile command."""
    try:
        decompiler = COBOLDecompiler()
        
        print("\n>>> DECOMPILATION MODE <<<")
        result = decompiler.decompile_file(args.input, args.output, args.passkey)
        
        print(f"\n[+] Decompilation completed successfully!")
        print(f"  Input:  {result['input_file']}")
        print(f"  Output: {result['output_file']}")
        print(f"  Size:   {result['source_file_size']} bytes")
        print(f"  Time:   {result['statistics']['decompile_time']:.3f} seconds")
        print(f"  Lines:  {result['statistics']['source_lines_recovered']}")
        
        if args.verbose:
            orig = result['original_info']
            print(f"\n[*] Original Information:")
            print(f"  Filename:        {orig['source_filename']}")
            print(f"  Compile time:    {orig['compile_time']}")
            print(f"  Compiler ver:    {orig['compiler_version']}")
            
            val = result['validation']
            print(f"\n[*] Validation:")
            print(f"  Valid:           {val['valid']}")
            print(f"  Divisions:       {val['statistics']['divisions_found']}")
            
            if val['warnings']:
                print(f"  Warnings:        {len(val['warnings'])}")
        
        print(f"\n[*] Passkey verified successfully")
        
    except Exception as e:
        print(f"\n[-] Decompilation failed: {e}")
        sys.exit(1)


def verify_command(args):
    """Handle verify command."""
    try:
        from src.load_module import load_load_module
        from src.security import prompt_for_passkey
        
        decompiler = COBOLDecompiler()
        
        print("\n>>> VERIFICATION MODE <<<")
        
        # Load module
        load_module_data = load_load_module(args.input)
        
        # Get passkey
        passkey = args.passkey or prompt_for_passkey("verification")
        
        # Verify
        result = decompiler.verify_load_module(load_module_data, passkey)
        
        print(f"\n[*] Verification Results:")
        print(f"  Load module:     {args.input}")
        print(f"  Size:            {len(load_module_data)} bytes")
        print(f"  Passkey valid:   {'[+]' if result['passkey_valid'] else '[-]'}")
        print(f"  Module valid:    {'[+]' if result['module_info']['valid'] else '[-]'}")
        print(f"  Security OK:     {'[+]' if result['security_verified'] else '[-]'}")
        
        if result['module_info']['valid']:
            info = result['module_info']
            print(f"\n[*] Module Information:")
            print(f"  Original file:   {info['source_filename']}")
            print(f"  Compile time:    {info['compile_time']}")
            print(f"  Source lines:    {info['source_lines']}")
            print(f"  Hash algorithm:  {info['hash_algorithm']}")
        
        if not result['security_verified']:
            print(f"\n[-] Verification failed - Invalid passkey or corrupted module")
            sys.exit(1)
        else:
            print(f"\n[+] Verification successful - Module is authentic")
        
    except Exception as e:
        print(f"\n[-] Verification failed: {e}")
        sys.exit(1)


def info_command(args):
    """Handle info command."""
    compiler = COBOLCompiler()
    decompiler = COBOLDecompiler()
    security = SecurityManager()
    
    print("\n📋 System Information:")
    
    # Compiler info
    comp_info = compiler.get_compiler_info()
    print(f"\n🔧 Compiler:")
    print(f"  Name:            {comp_info['name']}")
    print(f"  Version:         {comp_info['version']}")
    print(f"  Author:          {comp_info['author']}")
    
    # Decompiler info
    decomp_info = decompiler.get_decompiler_info()
    print(f"\n[*] Decompiler:")
    print(f"  Name:            {decomp_info['name']}")
    print(f"  Version:         {decomp_info['version']}")
    
    # Security info
    sec_info = security.get_hash_info()
    print(f"\n[*] Security:")
    print(f"  Algorithm:       {sec_info['algorithm']}")
    print(f"  Salt length:     {sec_info['salt_length']} bytes")
    print(f"  Hash length:     {sec_info['hash_length']} bytes")
    print(f"  Passkey format:  {sec_info['passkey_length']} {sec_info['passkey_format']} characters")
    
    # Supported features
    print(f"\n[*] Supported COBOL Features:")
    for feature in comp_info['supported_divisions']:
        print(f"  • {feature}")
    
    print(f"\n📝 Supported Statements:")
    for stmt in comp_info['supported_statements']:
        print(f"  • {stmt}")


def create_sample_command(args):
    """Create a sample COBOL program."""
    sample_code = """       IDENTIFICATION DIVISION.
       PROGRAM-ID. HELLO-WORLD.
       AUTHOR. M-TECH-STUDENT.
       DATE-WRITTEN. TODAY.

       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 WS-MESSAGE    PIC X(30) VALUE 'Hello from COBOL Compiler!'.
       01 WS-COUNTER    PIC 9(3) VALUE 001.
       01 WS-NAME       PIC X(20) VALUE SPACES.

       PROCEDURE DIVISION.
       MAIN-LOGIC.
           DISPLAY 'COBOL Compiler Demo Program'.
           DISPLAY '============================'.
           DISPLAY WS-MESSAGE.
           DISPLAY 'Enter your name: ' WITH NO ADVANCING.
           ACCEPT WS-NAME.
           DISPLAY 'Hello, ' WS-NAME '!'.
           MOVE 42 TO WS-COUNTER.
           DISPLAY 'Counter value: ' WS-COUNTER.
           DISPLAY 'Program completed successfully.'.
           STOP RUN.
"""
    
    output_file = args.output or "sample_program.cob"
    
    try:
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(sample_code)
        
        print(f"\n[+] Sample COBOL program created: {output_file}")
        print(f"  Lines: {len(sample_code.splitlines())}")
        print(f"  Size:  {len(sample_code.encode('utf-8'))} bytes")
        print(f"\nTo compile this program:")
        print(f"  python main.py compile {output_file} {output_file.replace('.cob', '.load')}")
        
    except Exception as e:
        print(f"\n[-] Failed to create sample: {e}")
        sys.exit(1)


def main():
    """Main application entry point."""
    parser = argparse.ArgumentParser(
        description='COBOL Compiler & Decompiler with Passkey Protection',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Compile a COBOL program
  python main.py compile program.cob program.load
  
  # Decompile a load module
  python main.py decompile program.load recovered.cob
  
  # Verify a load module
  python main.py verify program.load
  
  # Show system information
  python main.py info
  
  # Create a sample program
  python main.py sample hello.cob
        """
    )
    
    # Add subcommands
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # Compile command
    compile_parser = subparsers.add_parser('compile', help='Compile COBOL source to load module')
    compile_parser.add_argument('input', help='Input COBOL source file (.cob)')
    compile_parser.add_argument('output', help='Output load module file (.load)')
    compile_parser.add_argument('--passkey', help='8-character alphanumeric passkey')
    compile_parser.add_argument('--verbose', '-v', action='store_true', help='Verbose output')
    
    # Decompile command
    decompile_parser = subparsers.add_parser('decompile', help='Decompile load module to COBOL source')
    decompile_parser.add_argument('input', help='Input load module file (.load)')
    decompile_parser.add_argument('output', help='Output COBOL source file (.cob)')
    decompile_parser.add_argument('--passkey', help='8-character alphanumeric passkey')
    decompile_parser.add_argument('--verbose', '-v', action='store_true', help='Verbose output')
    
    # Verify command
    verify_parser = subparsers.add_parser('verify', help='Verify load module passkey')
    verify_parser.add_argument('input', help='Input load module file (.load)')
    verify_parser.add_argument('--passkey', help='8-character alphanumeric passkey')
    
    # Info command
    info_parser = subparsers.add_parser('info', help='Show system information')
    
    # Sample command
    sample_parser = subparsers.add_parser('sample', help='Create sample COBOL program')
    sample_parser.add_argument('output', nargs='?', help='Output file name (default: sample_program.cob)')
    
    # Parse arguments
    args = parser.parse_args()
    
    # Show banner
    print_banner()
    
    # Handle commands
    if args.command == 'compile':
        compile_command(args)
    elif args.command == 'decompile':
        decompile_command(args)
    elif args.command == 'verify':
        verify_command(args)
    elif args.command == 'info':
        info_command(args)
    elif args.command == 'sample':
        create_sample_command(args)
    else:
        parser.print_help()
        print(f"\nUse 'python main.py <command> --help' for command-specific help")


if __name__ == "__main__":
    main()

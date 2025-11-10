"""
COBOL Lexical Analyzer
Tokenizes COBOL source code into meaningful tokens.
"""

import re
from enum import Enum
from typing import List, NamedTuple, Optional, Iterator
from dataclasses import dataclass


class TokenType(Enum):
    """COBOL Token Types"""
    # Divisions
    IDENTIFICATION = "IDENTIFICATION"
    ENVIRONMENT = "ENVIRONMENT"
    DATA = "DATA"
    PROCEDURE = "PROCEDURE"
    DIVISION = "DIVISION"
    
    # Sections
    PROGRAM_ID = "PROGRAM-ID"
    AUTHOR = "AUTHOR"
    DATE_WRITTEN = "DATE-WRITTEN"
    DATE_COMPILED = "DATE-COMPILED"
    
    # Data types and pictures
    PIC = "PIC"
    PICTURE = "PICTURE"
    VALUE = "VALUE"
    
    # Data levels
    LEVEL_01 = "01"
    LEVEL_05 = "05"
    LEVEL_10 = "10"
    LEVEL_15 = "15"
    LEVEL_20 = "20"
    LEVEL_77 = "77"
    LEVEL_88 = "88"
    
    # Statements
    MOVE = "MOVE"
    TO = "TO"
    DISPLAY = "DISPLAY"
    ACCEPT = "ACCEPT"
    ADD = "ADD"
    SUBTRACT = "SUBTRACT"
    MULTIPLY = "MULTIPLY"
    DIVIDE = "DIVIDE"
    COMPUTE = "COMPUTE"
    IF = "IF"
    ELSE = "ELSE"
    END_IF = "END-IF"
    PERFORM = "PERFORM"
    STOP = "STOP"
    RUN = "RUN"
    EXIT = "EXIT"
    
    # Working storage
    WORKING_STORAGE = "WORKING-STORAGE"
    SECTION = "SECTION"
    
    # Literals and identifiers
    STRING_LITERAL = "STRING_LITERAL"
    NUMERIC_LITERAL = "NUMERIC_LITERAL"
    IDENTIFIER = "IDENTIFIER"
    
    # Figurative constants
    SPACES = "SPACES"
    ZEROS = "ZEROS"
    ZEROES = "ZEROES"
    HIGH_VALUES = "HIGH-VALUES"
    LOW_VALUES = "LOW-VALUES"
    QUOTES = "QUOTES"
    ALL = "ALL"
    
    # Operators
    EQUALS = "="
    PLUS = "+"
    MINUS = "-"
    MULTIPLY_OP = "*"
    DIVIDE_OP = "/"
    
    # Punctuation
    DOT = "."
    COMMA = ","
    SEMICOLON = ";"
    LPAREN = "("
    RPAREN = ")"
    
    # Special
    NEWLINE = "NEWLINE"
    EOF = "EOF"
    UNKNOWN = "UNKNOWN"


@dataclass
class Token:
    """Represents a COBOL token"""
    type: TokenType
    value: str
    line: int
    column: int
    
    def __str__(self):
        return f"Token({self.type.value}, '{self.value}', {self.line}:{self.column})"


class COBOLLexer:
    """COBOL Lexical Analyzer"""
    
    def __init__(self):
        """Initialize the lexer with COBOL keywords and patterns."""
        
        # COBOL keywords (case-insensitive)
        self.keywords = {
            'IDENTIFICATION': TokenType.IDENTIFICATION,
            'ENVIRONMENT': TokenType.ENVIRONMENT,
            'DATA': TokenType.DATA,
            'PROCEDURE': TokenType.PROCEDURE,
            'DIVISION': TokenType.DIVISION,
            'PROGRAM-ID': TokenType.PROGRAM_ID,
            'AUTHOR': TokenType.AUTHOR,
            'DATE-WRITTEN': TokenType.DATE_WRITTEN,
            'DATE-COMPILED': TokenType.DATE_COMPILED,
            'PIC': TokenType.PIC,
            'PICTURE': TokenType.PICTURE,
            'VALUE': TokenType.VALUE,
            'MOVE': TokenType.MOVE,
            'TO': TokenType.TO,
            'DISPLAY': TokenType.DISPLAY,
            'ACCEPT': TokenType.ACCEPT,
            'ADD': TokenType.ADD,
            'SUBTRACT': TokenType.SUBTRACT,
            'MULTIPLY': TokenType.MULTIPLY,
            'DIVIDE': TokenType.DIVIDE,
            'COMPUTE': TokenType.COMPUTE,
            'IF': TokenType.IF,
            'ELSE': TokenType.ELSE,
            'END-IF': TokenType.END_IF,
            'PERFORM': TokenType.PERFORM,
            'STOP': TokenType.STOP,
            'RUN': TokenType.RUN,
            'EXIT': TokenType.EXIT,
            'WORKING-STORAGE': TokenType.WORKING_STORAGE,
            'SECTION': TokenType.SECTION,
            # Figurative constants
            'SPACES': TokenType.SPACES,
            'ZEROS': TokenType.ZEROS,
            'ZEROES': TokenType.ZEROES,
            'HIGH-VALUES': TokenType.HIGH_VALUES,
            'LOW-VALUES': TokenType.LOW_VALUES,
            'QUOTES': TokenType.QUOTES,
            'ALL': TokenType.ALL,
            # Other COBOL keywords
            'WITH': TokenType.IDENTIFIER,
            'NO': TokenType.IDENTIFIER,
            'ADVANCING': TokenType.IDENTIFIER,
            'TODAY': TokenType.IDENTIFIER,
        }
        
        # Level numbers
        self.level_numbers = {
            '01': TokenType.LEVEL_01,
            '05': TokenType.LEVEL_05,
            '10': TokenType.LEVEL_10,
            '15': TokenType.LEVEL_15,
            '20': TokenType.LEVEL_20,
            '77': TokenType.LEVEL_77,
            '88': TokenType.LEVEL_88,
        }
        
        # Token patterns (order matters!)
        self.token_patterns = [
            # Comments (ignore)
            (r'\*.*$', None),
            
            # String literals
            (r"'([^']*)'", TokenType.STRING_LITERAL),
            (r'"([^"]*)"', TokenType.STRING_LITERAL),
            
            # Picture clauses (must be before identifiers)
            (r'[X9A]+\(\d+\)', TokenType.IDENTIFIER),  # PIC X(30), 9(3), etc.
            (r'[X9A]+', TokenType.IDENTIFIER),         # PIC X, 9, etc.
            
            # Numeric literals (without trailing period)
            (r'\d+(?=\s|$|\.)', TokenType.NUMERIC_LITERAL),
            
            # Operators
            (r'=', TokenType.EQUALS),
            (r'\+', TokenType.PLUS),
            (r'-', TokenType.MINUS),
            (r'\*', TokenType.MULTIPLY_OP),
            (r'/', TokenType.DIVIDE_OP),
            
            # Punctuation
            (r'\.', TokenType.DOT),
            (r',', TokenType.COMMA),
            (r';', TokenType.SEMICOLON),
            (r'\(', TokenType.LPAREN),
            (r'\)', TokenType.RPAREN),
            
            # Identifiers and keywords (must be after operators)
            (r'[A-Za-z][A-Za-z0-9\-_]*', TokenType.IDENTIFIER),
            
            # Level numbers
            (r'\d{2}', TokenType.IDENTIFIER),  # Will be checked against level_numbers
        ]
        
        # Compile patterns
        self.compiled_patterns = [
            (re.compile(pattern, re.IGNORECASE | re.MULTILINE), token_type)
            for pattern, token_type in self.token_patterns
        ]
    
    def tokenize(self, source_code: str) -> List[Token]:
        """
        Tokenize COBOL source code into a list of tokens.
        
        Args:
            source_code: COBOL source code string
            
        Returns:
            List[Token]: List of tokens
        """
        tokens = []
        lines = source_code.split('\n')
        
        for line_num, line in enumerate(lines, 1):
            # Skip empty lines and comments
            if not line.strip() or line.strip().startswith('*'):
                continue
            
            # Remove COBOL area A/B formatting (columns 1-6 are line numbers, 7 is continuation)
            # Handle both traditional COBOL format and modern indented format
            if len(line) > 6 and line[6] in [' ', '*']:
                # Traditional COBOL format - skip first 7 characters
                line = line[7:]
            elif line.startswith('       '):
                # Modern indented format - keep the indentation for parsing
                pass
            else:
                # Already clean format, use as-is
                pass
            
            line_tokens = self._tokenize_line(line, line_num)
            tokens.extend(line_tokens)
            
            # Add newline token if line had content
            if line_tokens:
                tokens.append(Token(TokenType.NEWLINE, '\\n', line_num, len(line)))
        
        # Add EOF token
        tokens.append(Token(TokenType.EOF, '', len(lines) + 1, 0))
        
        return tokens
    
    def _tokenize_line(self, line: str, line_num: int) -> List[Token]:
        """
        Tokenize a single line of COBOL code.
        
        Args:
            line: Line of COBOL code
            line_num: Line number
            
        Returns:
            List[Token]: Tokens found in the line
        """
        tokens = []
        position = 0
        
        while position < len(line):
            # Skip whitespace
            if line[position].isspace():
                position += 1
                continue
            
            # Try to match each pattern
            matched = False
            
            for pattern, token_type in self.compiled_patterns:
                match = pattern.match(line, position)
                if match:
                    value = match.group(0)
                    
                    # Skip comments
                    if token_type is None:
                        position = len(line)  # Skip rest of line
                        matched = True
                        break
                    
                    # Determine actual token type
                    actual_token_type = self._get_token_type(value, token_type)
                    
                    # Create token
                    token = Token(
                        type=actual_token_type,
                        value=value,
                        line=line_num,
                        column=position + 1
                    )
                    tokens.append(token)
                    
                    position = match.end()
                    matched = True
                    break
            
            if not matched:
                # Unknown character
                token = Token(
                    type=TokenType.UNKNOWN,
                    value=line[position],
                    line=line_num,
                    column=position + 1
                )
                tokens.append(token)
                position += 1
        
        return tokens
    
    def _get_token_type(self, value: str, default_type: TokenType) -> TokenType:
        """
        Determine the actual token type based on value.
        
        Args:
            value: Token value
            default_type: Default token type from pattern
            
        Returns:
            TokenType: Actual token type
        """
        # Check if it's a keyword
        upper_value = value.upper()
        if upper_value in self.keywords:
            return self.keywords[upper_value]
        
        # Check if it's a level number
        if value in self.level_numbers:
            return self.level_numbers[value]
        
        return default_type
    
    def print_tokens(self, tokens: List[Token]) -> None:
        """
        Print tokens in a readable format.
        
        Args:
            tokens: List of tokens to print
        """
        for token in tokens:
            if token.type != TokenType.NEWLINE:
                print(f"{token.line:3}:{token.column:2} {token.type.value:15} '{token.value}'")


def tokenize_file(filename: str) -> List[Token]:
    """
    Tokenize a COBOL source file.
    
    Args:
        filename: Path to COBOL source file
        
    Returns:
        List[Token]: List of tokens
        
    Raises:
        FileNotFoundError: If file doesn't exist
        IOError: If file can't be read
    """
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            source_code = f.read()
        
        lexer = COBOLLexer()
        return lexer.tokenize(source_code)
    
    except FileNotFoundError:
        raise FileNotFoundError(f"COBOL source file not found: {filename}")
    except IOError as e:
        raise IOError(f"Error reading COBOL source file: {e}")


if __name__ == "__main__":
    # Test the lexer
    test_code = """
       IDENTIFICATION DIVISION.
       PROGRAM-ID. HELLO-WORLD.
       AUTHOR. STUDENT.
       
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 WS-MESSAGE PIC X(20) VALUE 'Hello, World!'.
       01 WS-COUNT   PIC 9(3) VALUE 0.
       
       PROCEDURE DIVISION.
       MAIN-LOGIC.
           DISPLAY WS-MESSAGE.
           MOVE 10 TO WS-COUNT.
           DISPLAY 'Count is: ' WS-COUNT.
           STOP RUN.
    """
    
    print("Testing COBOL Lexer...")
    lexer = COBOLLexer()
    tokens = lexer.tokenize(test_code)
    
    print(f"\nFound {len(tokens)} tokens:")
    lexer.print_tokens(tokens)
    
    print("\nLexer ready for use!")

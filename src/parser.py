"""
COBOL Parser
Converts tokens into an Abstract Syntax Tree (AST).
"""

from typing import List, Dict, Any, Optional, Union
from src.lexer import Token, TokenType, COBOLLexer


class ASTNode:
    """Base class for AST nodes"""
    def __init__(self, node_type: str, line: int = 0, column: int = 0):
        self.type = node_type
        self.line = line
        self.column = column


class ProgramNode(ASTNode):
    """Root program node"""
    def __init__(self, program_id: str, line: int = 0, column: int = 0):
        super().__init__("program", line, column)
        self.program_id = program_id
        self.identification = None
        self.environment = None
        self.data = None
        self.procedure = None


class IdentificationNode(ASTNode):
    """Identification Division node"""
    def __init__(self, program_id: str, line: int = 0, column: int = 0):
        super().__init__("identification_division", line, column)
        self.program_id = program_id
        self.author = None
        self.date_written = None
        self.date_compiled = None


class DataNode(ASTNode):
    """Data Division node"""
    def __init__(self, working_storage: List['DataItemNode'] = None, line: int = 0, column: int = 0):
        super().__init__("data_division", line, column)
        self.working_storage = working_storage or []


class DataItemNode(ASTNode):
    """Data item (variable) node"""
    def __init__(self, level: int, name: str, picture: str = None, value: str = None, line: int = 0, column: int = 0):
        super().__init__("data_item", line, column)
        self.level = level
        self.name = name
        self.picture = picture
        self.value = value


class ProcedureNode(ASTNode):
    """Procedure Division node"""
    def __init__(self, statements: List['StatementNode'] = None, line: int = 0, column: int = 0):
        super().__init__("procedure_division", line, column)
        self.statements = statements or []


class StatementNode(ASTNode):
    """Base statement node"""
    def __init__(self, statement_type: str, line: int = 0, column: int = 0):
        super().__init__(statement_type, line, column)


class DisplayNode(StatementNode):
    """DISPLAY statement node"""
    def __init__(self, expressions: List[str], line: int = 0, column: int = 0):
        super().__init__("display_statement", line, column)
        self.expressions = expressions


class MoveNode(StatementNode):
    """MOVE statement node"""
    def __init__(self, source: str, target: str, line: int = 0, column: int = 0):
        super().__init__("move_statement", line, column)
        self.source = source
        self.target = target


class AcceptNode(StatementNode):
    """ACCEPT statement node"""
    def __init__(self, variable: str, line: int = 0, column: int = 0):
        super().__init__("accept_statement", line, column)
        self.variable = variable


class StopNode(StatementNode):
    """STOP RUN statement node"""
    def __init__(self, line: int = 0, column: int = 0):
        super().__init__("stop_statement", line, column)


class EnvironmentNode(ASTNode):
    """Environment Division node (placeholder)"""
    def __init__(self, line: int = 0, column: int = 0):
        super().__init__("environment_division", line, column)


class ParseError(Exception):
    """Custom exception for parsing errors"""
    def __init__(self, message: str, token: Optional[Token] = None):
        self.message = message
        self.token = token
        if token:
            super().__init__(f"Parse error at line {token.line}, column {token.column}: {message}")
        else:
            super().__init__(f"Parse error: {message}")


class COBOLParser:
    """COBOL Parser - converts tokens to AST"""
    
    def __init__(self, tokens: List[Token]):
        """
        Initialize parser with token list.
        
        Args:
            tokens: List of tokens from lexer
        """
        self.tokens = tokens
        self.position = 0
        self.current_token = self.tokens[0] if tokens else None
    
    def parse(self) -> ProgramNode:
        """
        Parse tokens into an AST.
        
        Returns:
            ProgramNode: Root node of the AST
            
        Raises:
            ParseError: If parsing fails
        """
        try:
            return self._parse_program()
        except IndexError:
            raise ParseError("Unexpected end of input")
    
    def _advance(self) -> None:
        """Move to the next token."""
        if self.position < len(self.tokens) - 1:
            self.position += 1
            self.current_token = self.tokens[self.position]
        else:
            self.current_token = None
    
    def _peek(self, offset: int = 1) -> Optional[Token]:
        """
        Look ahead at future tokens.
        
        Args:
            offset: Number of positions to look ahead
            
        Returns:
            Token or None if beyond end
        """
        peek_pos = self.position + offset
        if peek_pos < len(self.tokens):
            return self.tokens[peek_pos]
        return None
    
    def _expect(self, expected_type: TokenType) -> Token:
        """
        Expect a specific token type and advance.
        
        Args:
            expected_type: Expected token type
            
        Returns:
            Token: The expected token
            
        Raises:
            ParseError: If token doesn't match
        """
        if not self.current_token:
            raise ParseError(f"Expected {expected_type.value}, got end of input")
        
        if self.current_token.type != expected_type:
            raise ParseError(
                f"Expected {expected_type.value}, got {self.current_token.type.value}",
                self.current_token
            )
        
        token = self.current_token
        self._advance()
        return token
    
    def _skip_newlines(self) -> None:
        """Skip newline tokens."""
        while self.current_token and self.current_token.type == TokenType.NEWLINE:
            self._advance()
    
    def _parse_program(self) -> ProgramNode:
        """Parse the entire COBOL program."""
        self._skip_newlines()
        
        program_node = ProgramNode("UNKNOWN")
        
        # Parse divisions in order
        while self.current_token and self.current_token.type != TokenType.EOF:
            self._skip_newlines()
            
            if not self.current_token or self.current_token.type == TokenType.EOF:
                break
            
            if self.current_token.type == TokenType.IDENTIFICATION:
                program_node.identification = self._parse_identification_division()
                program_node.program_id = program_node.identification.program_id
            
            elif self.current_token.type == TokenType.ENVIRONMENT:
                program_node.environment = self._parse_environment_division()
            
            elif self.current_token.type == TokenType.DATA:
                program_node.data = self._parse_data_division()
            
            elif self.current_token.type == TokenType.PROCEDURE:
                program_node.procedure = self._parse_procedure_division()
            
            else:
                # Skip unknown tokens
                self._advance()
        
        return program_node
    
    def _parse_identification_division(self) -> IdentificationNode:
        """Parse IDENTIFICATION DIVISION."""
        line = self.current_token.line
        self._expect(TokenType.IDENTIFICATION)
        self._expect(TokenType.DIVISION)
        self._expect(TokenType.DOT)
        self._skip_newlines()
        
        identification = IdentificationNode("UNKNOWN", line)
        
        # Parse PROGRAM-ID
        if self.current_token and self.current_token.type == TokenType.PROGRAM_ID:
            self._advance()  # PROGRAM-ID
            self._expect(TokenType.DOT)
            
            if self.current_token and self.current_token.type == TokenType.IDENTIFIER:
                identification.program_id = self.current_token.value
                self._advance()
            
            self._expect(TokenType.DOT)
            self._skip_newlines()
        
        # Parse optional AUTHOR
        if self.current_token and self.current_token.type == TokenType.AUTHOR:
            self._advance()  # AUTHOR
            self._expect(TokenType.DOT)
            
            if self.current_token and self.current_token.type == TokenType.IDENTIFIER:
                identification.author = self.current_token.value
                self._advance()
            
            self._expect(TokenType.DOT)
            self._skip_newlines()
        
        return identification
    
    def _parse_environment_division(self) -> EnvironmentNode:
        """Parse ENVIRONMENT DIVISION (placeholder)."""
        line = self.current_token.line
        self._expect(TokenType.ENVIRONMENT)
        self._expect(TokenType.DIVISION)
        self._expect(TokenType.DOT)
        self._skip_newlines()
        
        # Skip content until next division
        while (self.current_token and 
               self.current_token.type not in [TokenType.DATA, TokenType.PROCEDURE, TokenType.EOF]):
            self._advance()
        
        return EnvironmentNode(line)
    
    def _parse_data_division(self) -> DataNode:
        """Parse DATA DIVISION."""
        line = self.current_token.line
        self._expect(TokenType.DATA)
        self._expect(TokenType.DIVISION)
        self._expect(TokenType.DOT)
        self._skip_newlines()
        
        data_items = []
        
        # Parse WORKING-STORAGE SECTION
        if self.current_token and self.current_token.type == TokenType.WORKING_STORAGE:
            self._advance()  # WORKING-STORAGE
            self._expect(TokenType.SECTION)
            self._expect(TokenType.DOT)
            self._skip_newlines()
            
            # Parse data items
            while (self.current_token and 
                   self.current_token.type in [TokenType.LEVEL_01, TokenType.LEVEL_05, 
                                              TokenType.LEVEL_10, TokenType.LEVEL_77]):
                data_item = self._parse_data_item()
                data_items.append(data_item)
                self._skip_newlines()
        
        return DataNode(data_items, line)
    
    def _parse_data_item(self) -> DataItemNode:
        """Parse a data item (variable declaration)."""
        line = self.current_token.line
        
        # Get level number
        level_token = self.current_token
        level_map = {
            TokenType.LEVEL_01: 1,
            TokenType.LEVEL_05: 5,
            TokenType.LEVEL_10: 10,
            TokenType.LEVEL_77: 77
        }
        level = level_map.get(level_token.type, 1)
        self._advance()
        
        # Get variable name
        name_token = self._expect(TokenType.IDENTIFIER)
        name = name_token.value
        
        data_item = DataItemNode(level, name, line=line)
        
        # Parse optional PIC clause
        if self.current_token and self.current_token.type in [TokenType.PIC, TokenType.PICTURE]:
            self._advance()  # PIC
            
            if self.current_token:
                # Handle simple PIC or PIC with parentheses like X(30)
                pic_value = self.current_token.value
                self._advance()
                
                # If next token is '(', it's part of the picture clause
                if self.current_token and self.current_token.type == TokenType.LPAREN:
                    pic_value += self.current_token.value  # '('
                    self._advance()
                    
                    if self.current_token:
                        pic_value += self.current_token.value  # number
                        self._advance()
                    
                    if self.current_token and self.current_token.type == TokenType.RPAREN:
                        pic_value += self.current_token.value  # ')'
                        self._advance()
                
                data_item.picture = pic_value
        
        # Parse optional VALUE clause
        if self.current_token and self.current_token.type == TokenType.VALUE:
            self._advance()  # VALUE
            
            if self.current_token and self.current_token.type in [TokenType.STRING_LITERAL, 
                                                                  TokenType.NUMERIC_LITERAL,
                                                                  TokenType.SPACES,
                                                                  TokenType.ZEROS,
                                                                  TokenType.ZEROES,
                                                                  TokenType.HIGH_VALUES,
                                                                  TokenType.LOW_VALUES,
                                                                  TokenType.QUOTES,
                                                                  TokenType.ALL]:
                data_item.value = self.current_token.value
                self._advance()
        
        self._expect(TokenType.DOT)
        return data_item
    
    def _parse_procedure_division(self) -> ProcedureNode:
        """Parse PROCEDURE DIVISION."""
        line = self.current_token.line
        self._expect(TokenType.PROCEDURE)
        self._expect(TokenType.DIVISION)
        self._expect(TokenType.DOT)
        self._skip_newlines()
        
        statements = []
        
        # Parse statements until EOF
        while self.current_token and self.current_token.type != TokenType.EOF:
            self._skip_newlines()
            
            if not self.current_token or self.current_token.type == TokenType.EOF:
                break
            
            # Skip paragraph labels
            if (self.current_token.type == TokenType.IDENTIFIER and 
                self._peek() and self._peek().type == TokenType.DOT):
                self._advance()  # label
                self._advance()  # dot
                self._skip_newlines()
                continue
            
            statement = self._parse_statement()
            if statement:
                statements.append(statement)
        
        return ProcedureNode(statements, line)
    
    def _parse_statement(self) -> Optional[StatementNode]:
        """Parse a single statement."""
        if not self.current_token:
            return None
        
        line = self.current_token.line
        column = self.current_token.column
        
        if self.current_token.type == TokenType.DISPLAY:
            return self._parse_display_statement(line, column)
        
        elif self.current_token.type == TokenType.MOVE:
            return self._parse_move_statement(line, column)
        
        elif self.current_token.type == TokenType.ACCEPT:
            return self._parse_accept_statement(line, column)
        
        elif self.current_token.type == TokenType.STOP:
            return self._parse_stop_statement(line, column)
        
        else:
            # Skip unknown statement
            self._advance()
            return None
    
    def _parse_display_statement(self, line: int, column: int) -> DisplayNode:
        """Parse DISPLAY statement."""
        self._expect(TokenType.DISPLAY)
        
        expressions = []
        
        # Collect all expressions until dot
        while (self.current_token and 
               self.current_token.type != TokenType.DOT and 
               self.current_token.type != TokenType.NEWLINE):
            
            if self.current_token.type in [TokenType.STRING_LITERAL, 
                                          TokenType.IDENTIFIER, 
                                          TokenType.NUMERIC_LITERAL]:
                expressions.append(self.current_token.value)
            
            self._advance()
        
        self._expect(TokenType.DOT)
        return DisplayNode(expressions, line, column)
    
    def _parse_move_statement(self, line: int, column: int) -> MoveNode:
        """Parse MOVE statement."""
        self._expect(TokenType.MOVE)
        
        # Get source
        source_token = self.current_token
        source = source_token.value if source_token else ""
        self._advance()
        
        self._expect(TokenType.TO)
        
        # Get target
        target_token = self.current_token
        target = target_token.value if target_token else ""
        self._advance()
        
        self._expect(TokenType.DOT)
        return MoveNode(source, target, line, column)
    
    def _parse_accept_statement(self, line: int, column: int) -> AcceptNode:
        """Parse ACCEPT statement."""
        self._expect(TokenType.ACCEPT)
        
        variable_token = self._expect(TokenType.IDENTIFIER)
        variable = variable_token.value
        
        self._expect(TokenType.DOT)
        return AcceptNode(variable, line, column)
    
    def _parse_stop_statement(self, line: int, column: int) -> StopNode:
        """Parse STOP RUN statement."""
        self._expect(TokenType.STOP)
        self._expect(TokenType.RUN)
        self._expect(TokenType.DOT)
        
        return StopNode(line, column)


def parse_cobol(source_code: str) -> ProgramNode:
    """
    Parse COBOL source code into an AST.
    
    Args:
        source_code: COBOL source code string
        
    Returns:
        ProgramNode: Root AST node
        
    Raises:
        ParseError: If parsing fails
    """
    lexer = COBOLLexer()
    tokens = lexer.tokenize(source_code)
    
    parser = COBOLParser(tokens)
    return parser.parse()


def ast_to_dict(node: ASTNode) -> Dict[str, Any]:
    """
    Convert AST node to dictionary for serialization.
    
    Args:
        node: AST node to convert
        
    Returns:
        Dict representation of the AST
    """
    result = {'type': node.type}
    
    for field_name, field_value in node.__dict__.items():
        if field_name == 'type':
            continue
        
        if isinstance(field_value, ASTNode):
            result[field_name] = ast_to_dict(field_value)
        elif isinstance(field_value, list):
            result[field_name] = [
                ast_to_dict(item) if isinstance(item, ASTNode) else item
                for item in field_value
            ]
        else:
            result[field_name] = field_value
    
    return result


if __name__ == "__main__":
    # Test the parser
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
    
    print("Testing COBOL Parser...")
    
    try:
        ast = parse_cobol(test_code)
        print(f"Parsed successfully!")
        print(f"Program ID: {ast.program_id}")
        
        if ast.data and ast.data.working_storage:
            print(f"Data items: {len(ast.data.working_storage)}")
            for item in ast.data.working_storage:
                print(f"  {item.level:2} {item.name} PIC {item.picture} VALUE {item.value}")
        
        if ast.procedure and ast.procedure.statements:
            print(f"Statements: {len(ast.procedure.statements)}")
            for stmt in ast.procedure.statements:
                print(f"  {stmt.type}")
        
        # Convert to dict for JSON serialization
        ast_dict = ast_to_dict(ast)
        print(f"\nAST Dictionary keys: {list(ast_dict.keys())}")
        
    except ParseError as e:
        print(f"Parse error: {e}")
    
    print("\nParser ready for use!")

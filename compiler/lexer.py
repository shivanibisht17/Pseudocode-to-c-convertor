import re
from .tokens import Token, TokenType
from typing import List

def print_tokens(tokens: List[Token], indent=0):
    """Pretty print the tokens"""
    indent_str = "  " * indent
    print(f"\nTokens:")
    print(f"{indent_str}{'Type':<20} {'Value':<15} {'Line':<8} {'Column':<8}")
    print(f"{indent_str}{'-' * 51}")
    for token in tokens:
        print(f"{indent_str}{str(token.type):<20} {str(token.value):<15} {token.line:<8} {token.column:<8}")

class Lexer:
    def __init__(self, source: str):
        self.source = source
        self.position = 0
        self.line = 1
        self.column = 1
        self.current_char = self.source[0] if source else None
        
        # Define token patterns
        self.keyword_patterns = {
            TokenType.DECLARE: r'(?i)declare',
            TokenType.AS: r'(?i)as',
            TokenType.IF: r'(?i)if',
            TokenType.THEN: r'(?i)then',
            TokenType.ELSE: r'(?i)else',
            TokenType.END: r'(?i)end',
            TokenType.PRINT: r'(?i)print',
            TokenType.INPUT: r'(?i)input',
            TokenType.FOR: r'(?i)for',
            TokenType.TO: r'(?i)to',
            TokenType.DO: r'(?i)do',
        }
        
        self.operator_patterns = {
            TokenType.PLUS: r'\+',
            TokenType.MINUS: r'-',
            TokenType.MULTIPLY: r'\*',
            TokenType.DIVIDE: r'/',
            TokenType.MODULO: r'%',
            TokenType.EQUALS: r'==',
            TokenType.NOT_EQUALS: r'!=',
            TokenType.GREATER_THAN: r'>',
            TokenType.LESS_THAN: r'<',
            TokenType.GREATER_EQUALS: r'>=',
            TokenType.LESS_EQUALS: r'<=',
            TokenType.ASSIGNMENT: r'=|←',
            TokenType.COMMA: r',',
            TokenType.LPAREN: r'\(',
            TokenType.RPAREN: r'\)',
        }

    def advance(self):
        """Move to the next character"""
        self.position += 1
        self.column += 1
        if self.position < len(self.source):
            self.current_char = self.source[self.position]
        else:
            self.current_char = None

    def skip_whitespace(self):
        """Skip whitespace characters"""
        while self.current_char and self.current_char.isspace():
            if self.current_char == '\n':
                self.line += 1
                self.column = 1
            self.advance()

    def get_identifier(self) -> str:
        """Get an identifier or keyword"""
        result = ''
        start_column = self.column
        while self.current_char and (self.current_char.isalnum() or self.current_char == '_'):
            result += self.current_char
            self.advance()
        if not result:
            raise Exception(f'Expected identifier at line {self.line}, column {start_column}')
        return result

    def get_number(self) -> str:
        """Get a number"""
        result = ''
        start_column = self.column
        decimal_count = 0
        
        while self.current_char and (self.current_char.isdigit() or self.current_char == '.'):
            if self.current_char == '.':
                decimal_count += 1
                if decimal_count > 1:
                    raise Exception(f'Invalid number format at line {self.line}, column {start_column}')
            result += self.current_char
            self.advance()
            
        if not result:
            raise Exception(f'Expected number at line {self.line}, column {start_column}')
        return result

    def get_string(self) -> str:
        """Get a string literal"""
        result = ''
        start_column = self.column
        self.advance()  # Skip opening quote
        
        while self.current_char and self.current_char != '"':
            if self.current_char == '\n':
                raise Exception(f'Unterminated string at line {self.line}, column {start_column}')
            result += self.current_char
            self.advance()
            
        if not self.current_char:
            raise Exception(f'Unterminated string at line {self.line}, column {start_column}')
            
        self.advance()  # Skip closing quote
        return f'"{result}"'

    def get_next_token(self) -> Token:
        """Get the next token from the input"""
        while self.current_char:
            # Skip whitespace
            if self.current_char.isspace():
                self.skip_whitespace()
                continue

            # Try to match keywords first
            if self.current_char.isalpha():
                identifier = self.get_identifier()
                for token_type, pattern in self.keyword_patterns.items():
                    if re.match(pattern, identifier, re.IGNORECASE):
                        return Token(token_type, identifier.upper(), self.line, self.column - len(identifier))
                return Token(TokenType.IDENTIFIER, identifier, self.line, self.column - len(identifier))

            # Try to match operators
            for token_type, pattern in self.operator_patterns.items():
                match = re.match(pattern, self.source[self.position:])
                if match:
                    value = match.group(0)
                    token = Token(token_type, value, self.line, self.column)
                    for _ in range(len(value)):
                        self.advance()
                    return token

            # Handle numbers
            if self.current_char.isdigit():
                value = self.get_number()
                return Token(TokenType.NUMBER, value, self.line, self.column - len(value))

            # Handle strings
            if self.current_char == '"':
                value = self.get_string()
                return Token(TokenType.STRING, value, self.line, self.column - len(value))

            raise Exception(f'Invalid character: {self.current_char} at line {self.line}, column {self.column}')

        return Token(TokenType.EOF, '', self.line, self.column)

if __name__ == '__main__':
    # Test code
    sample_code = """
    DECLARE x AS INTEGER = 10
    DECLARE y AS INTEGER = 20
    IF x < y THEN
        PRINT x
    ELSE
        PRINT y
    END
    """
    
    # Create lexer and get all tokens
    lexer = Lexer(sample_code)
    tokens = []
    while True:
        token = lexer.get_next_token()
        tokens.append(token)
        if token.type == TokenType.EOF:
            break
    
    # Print all tokens
    print_tokens(tokens) 
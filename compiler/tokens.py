from enum import Enum
from dataclasses import dataclass

class TokenType(Enum):
    # Keywords
    DECLARE = "DECLARE"
    AS = "AS"
    IF = "IF"
    THEN = "THEN"
    ELSE = "ELSE"
    END = "END"
    PRINT = "PRINT"
    INPUT = "INPUT"
    FOR = "FOR"
    TO = "TO"
    DO = "DO"
    
    # Operators
    PLUS = "PLUS"
    MINUS = "MINUS"
    MULTIPLY = "MULTIPLY"
    DIVIDE = "DIVIDE"
    MODULO = "MODULO"
    EQUALS = "EQUALS"
    NOT_EQUALS = "NOT_EQUALS"
    GREATER_THAN = "GREATER_THAN"
    LESS_THAN = "LESS_THAN"
    GREATER_EQUALS = "GREATER_EQUALS"
    LESS_EQUALS = "LESS_EQUALS"
    ASSIGNMENT = "ASSIGNMENT"  # = or ←
    
    # Others
    IDENTIFIER = "IDENTIFIER"
    NUMBER = "NUMBER"
    STRING = "STRING"
    COMMA = "COMMA"
    LPAREN = "LPAREN"  # (
    RPAREN = "RPAREN"  # )
    EOF = "EOF"

@dataclass
class Token:
    type: TokenType
    value: str
    line: int
    column: int 
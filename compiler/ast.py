from dataclasses import dataclass
from typing import List, Optional
from .tokens import TokenType

class ASTNode:
    pass

@dataclass
class Program(ASTNode):
    statements: List[ASTNode]

@dataclass
class VariableDecl(ASTNode):
    name: str
    value: Optional[ASTNode]

@dataclass
class Assignment(ASTNode):
    name: str
    value: ASTNode

@dataclass
class BinaryOp(ASTNode):
    left: ASTNode
    op: TokenType
    right: ASTNode

@dataclass
class IfStatement(ASTNode):
    condition: ASTNode
    body: List[ASTNode]
    else_body: Optional[List[ASTNode]]

@dataclass
class ForLoop(ASTNode):
    var: str
    start: ASTNode
    end: ASTNode
    body: List[ASTNode]

@dataclass
class PrintStatement(ASTNode):
    value: ASTNode

@dataclass
class InputStatement(ASTNode):
    var: str 
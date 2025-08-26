from dataclasses import dataclass
from typing import List, Dict, Optional, Union
from .tokens import Token, TokenType
from .ast import (
    ASTNode, Program, VariableDecl, Assignment, BinaryOp,
    IfStatement, ForLoop, PrintStatement, InputStatement
)

@dataclass
class Symbol:
    name: str
    type: str
    value: Optional[Token] = None

class SymbolTable:
    def __init__(self):
        self.scopes: List[Dict[str, Symbol]] = [{}]

    def enter_scope(self):
        """Enter a new scope"""
        self.scopes.append({})

    def exit_scope(self):
        """Exit the current scope"""
        if len(self.scopes) > 1:
            self.scopes.pop()

    def define(self, symbol: Symbol):
        """Define a symbol in the current scope"""
        self.scopes[-1][symbol.name] = symbol

    def lookup(self, name: str) -> Optional[Symbol]:
        """Look up a symbol in all scopes"""
        for scope in reversed(self.scopes):
            if name in scope:
                return scope[name]
        return None

def print_symbol_table(symbols: Dict[str, Symbol], indent=0):
    """Pretty print the symbol table"""
    indent_str = "  " * indent
    print(f"\nSymbol Table:")
    print(f"{indent_str}{'Name':<15} {'Type':<10} {'Value':<10}")
    print(f"{indent_str}{'-' * 35}")
    for name, symbol in symbols.items():
        value_str = str(symbol.value.value) if symbol.value else "None"
        type_str = symbol.type if symbol.type else "Unknown"
        print(f"{indent_str}{name:<15} {type_str:<10} {value_str:<10}")

class SemanticAnalyzer:
    def __init__(self):
        self.symbols: Dict[str, Symbol] = {}

    def visit(self, node: Union[ASTNode, Token]):
        """Visit a node in the AST"""
        if isinstance(node, Token):
            return self.visit_Token(node)
        method_name = f'visit_{type(node).__name__}'
        visitor = getattr(self, method_name, self.generic_visit)
        return visitor(node)

    def visit_Token(self, token: Token):
        """Visit a token"""
        return token

    def generic_visit(self, node: ASTNode):
        """Default visitor method"""
        raise Exception(f'No visit_{type(node).__name__} method')

    def visit_Program(self, node):
        """Visit a program node"""
        for statement in node.statements:
            self.visit(statement)

    def visit_VariableDecl(self, node):
        """Visit a variable declaration node"""
        if node.name in self.symbols:
            raise Exception(f'Variable {node.name} already declared')
        self.symbols[node.name] = Symbol(node.name, "Unknown")
        if node.value:
            self.visit(node.value)
            self.symbols[node.name].value = node.value

    def visit_Assignment(self, node):
        """Visit an assignment node"""
        if node.name not in self.symbols:
            raise Exception(f'Variable {node.name} not declared')
        self.visit(node.value)
        self.symbols[node.name].value = node.value

    def visit_BinaryOp(self, node):
        """Visit a binary operation node"""
        self.visit(node.left)
        self.visit(node.right)

    def visit_IfStatement(self, node):
        """Visit an if statement node"""
        self.visit(node.condition)
        for statement in node.body:
            self.visit(statement)
        if node.else_body:
            for statement in node.else_body:
                self.visit(statement)

    def visit_ForLoop(self, node):
        """Visit a for loop node"""
        if node.var not in self.symbols:
            raise Exception(f'Variable {node.var} not declared')
        self.visit(node.start)
        self.visit(node.end)
        for statement in node.body:
            self.visit(statement)

    def visit_PrintStatement(self, node):
        """Visit a print statement node"""
        self.visit(node.value)

    def visit_InputStatement(self, node):
        """Visit an input statement node"""
        if node.var not in self.symbols:
            raise Exception(f'Variable {node.var} not declared')

if __name__ == '__main__':
    # Create a test symbol table
    analyzer = SemanticAnalyzer()
    
    # Add some test symbols with types
    analyzer.symbols['x'] = Symbol('x', 'INTEGER', Token(TokenType.NUMBER, '10', 1, 1))
    analyzer.symbols['y'] = Symbol('y', 'INTEGER', Token(TokenType.NUMBER, '20', 1, 1))
    analyzer.symbols['name'] = Symbol('name', 'STRING', Token(TokenType.STRING, '"John"', 1, 1))
    
    # Print the symbol table
    print_symbol_table(analyzer.symbols) 
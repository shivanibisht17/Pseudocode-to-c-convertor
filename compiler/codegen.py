from typing import Union
from .tokens import Token, TokenType
from .ast import (
    ASTNode, Program, VariableDecl, Assignment, BinaryOp,
    IfStatement, ForLoop, PrintStatement, InputStatement
)

class CodeGenerator:
    def __init__(self):
        self.indent_level = 0
        self.output = []

    def indent(self) -> str:
        """Get the current indentation string"""
        return '    ' * self.indent_level

    def visit(self, node: Union[ASTNode, Token]):
        """Visit a node and generate code"""
        method_name = f'visit_{type(node).__name__}'
        visitor = getattr(self, method_name, self.generic_visit)
        return visitor(node)

    def visit_Token(self, token: Token):
        """Visit a token"""
        if token.type == TokenType.STRING:
            return token.value
        return token.value

    def generic_visit(self, node: ASTNode):
        """Generic visitor for AST nodes"""
        raise Exception(f'No visit_{type(node).__name__} method')

    def visit_Program(self, node: Program):
        """Visit a program node"""
        self.output.append('#include <stdio.h>')
        self.output.append('#include <stdlib.h>')
        self.output.append('')
        self.output.append('int main() {')
        self.indent_level += 1
        
        for statement in node.statements:
            self.output.append(self.indent() + self.visit(statement))
            
        self.indent_level -= 1
        self.output.append('}')
        return '\n'.join(self.output)

    def visit_VariableDecl(self, node: VariableDecl):
        """Visit a variable declaration node"""
        if node.value:
            return f'float {node.name} = {self.visit(node.value)};'
        return f'float {node.name};'

    def visit_Assignment(self, node: Assignment):
        """Visit an assignment node"""
        return f'{node.name} = {self.visit(node.value)};'

    def visit_BinaryOp(self, node: BinaryOp):
        """Visit a binary operation node"""
        op_map = {
            TokenType.PLUS: '+',
            TokenType.MINUS: '-',
            TokenType.MULTIPLY: '*',
            TokenType.DIVIDE: '/',
            TokenType.MODULO: '%',
            TokenType.EQUALS: '==',
            TokenType.NOT_EQUALS: '!=',
            TokenType.GREATER_THAN: '>',
            TokenType.LESS_THAN: '<',
            TokenType.GREATER_EQUALS: '>=',
            TokenType.LESS_EQUALS: '<='
        }
        return f'({self.visit(node.left)} {op_map[node.op]} {self.visit(node.right)})'

    def visit_PrintStatement(self, node: PrintStatement):
        """Visit a print statement node"""
        return f'printf("%g\\n", {self.visit(node.value)});'

    def visit_InputStatement(self, node: InputStatement):
        """Visit an input statement node"""
        return f'scanf("%f", &{node.var});'

    def visit_IfStatement(self, node: IfStatement):
        """Visit an if statement node"""
        result = [f'if ({self.visit(node.condition)}) {{']
        self.indent_level += 1
        
        for statement in node.body:
            result.append(self.indent() + self.visit(statement))
            
        if node.else_body:
            self.indent_level -= 1
            result.append('} else {')
            self.indent_level += 1
            
            for statement in node.else_body:
                result.append(self.indent() + self.visit(statement))
                
        self.indent_level -= 1
        result.append('}')
        return '\n'.join(result)

    def visit_ForLoop(self, node: ForLoop):
        """Visit a for loop node"""
        result = [
            f'for ({node.var} = {self.visit(node.start)}; {node.var} <= {self.visit(node.end)}; {node.var}++) {{'
        ]
        self.indent_level += 1
        
        for statement in node.body:
            result.append(self.indent() + self.visit(statement))
            
        self.indent_level -= 1
        result.append('}')
        return '\n'.join(result) 
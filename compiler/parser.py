from typing import List, Union, Optional
from .tokens import Token, TokenType
from .ast import (
    Program, VariableDecl, Assignment, BinaryOp,
    IfStatement, ForLoop, PrintStatement, InputStatement
)
from .lexer import Lexer

def print_ast(node, indent=0):
    """Pretty print the AST"""
    indent_str = "  " * indent
    
    if isinstance(node, Program):
        print(f"{indent_str}Program:")
        for stmt in node.statements:
            print_ast(stmt, indent + 1)
    
    elif isinstance(node, VariableDecl):
        print(f"{indent_str}VariableDecl: {node.name}")
        if node.value:
            print_ast(node.value, indent + 1)
    
    elif isinstance(node, Assignment):
        print(f"{indent_str}Assignment: {node.name} =")
        print_ast(node.value, indent + 1)
    
    elif isinstance(node, BinaryOp):
        print(f"{indent_str}BinaryOp: {node.op}")
        print(f"{indent_str}  Left:")
        print_ast(node.left, indent + 2)
        print(f"{indent_str}  Right:")
        print_ast(node.right, indent + 2)
    
    elif isinstance(node, IfStatement):
        print(f"{indent_str}IfStatement:")
        print(f"{indent_str}  Condition:")
        print_ast(node.condition, indent + 2)
        print(f"{indent_str}  Then:")
        for stmt in node.body:
            print_ast(stmt, indent + 2)
        if node.else_body:
            print(f"{indent_str}  Else:")
            for stmt in node.else_body:
                print_ast(stmt, indent + 2)
    
    elif isinstance(node, ForLoop):
        print(f"{indent_str}ForLoop: {node.var}")
        print(f"{indent_str}  Start:")
        print_ast(node.start, indent + 2)
        print(f"{indent_str}  End:")
        print_ast(node.end, indent + 2)
        print(f"{indent_str}  Body:")
        for stmt in node.body:
            print_ast(stmt, indent + 2)
    
    elif isinstance(node, PrintStatement):
        print(f"{indent_str}PrintStatement:")
        print_ast(node.value, indent + 1)
    
    elif isinstance(node, InputStatement):
        print(f"{indent_str}InputStatement: {node.var}")
    
    elif isinstance(node, Token):
        print(f"{indent_str}Token: {node.type} = {node.value}")

class Parser:
    def __init__(self, lexer: Lexer):
        self.lexer = lexer
        self.current_token = self.lexer.get_next_token()

    def eat(self, token_type: TokenType):
        """Consume a token of the expected type"""
        if self.current_token.type == token_type:
            self.current_token = self.lexer.get_next_token()
        else:
            raise Exception(f'Expected {token_type}, got {self.current_token.type}')

    def program(self) -> Program:
        """Parse a program"""
        statements = []
        while self.current_token.type != TokenType.EOF:
            statements.append(self.statement())
        return Program(statements)

    def statement(self) -> Union[VariableDecl, List[VariableDecl], Assignment, IfStatement, ForLoop, PrintStatement, InputStatement]:
        """Parse a statement"""
        if self.current_token.type == TokenType.DECLARE:
            return self.variable_decl()
        elif self.current_token.type == TokenType.IF:
            return self.if_statement()
        elif self.current_token.type == TokenType.FOR:
            return self.for_loop()
        elif self.current_token.type == TokenType.PRINT:
            return self.print_statement()
        elif self.current_token.type == TokenType.INPUT:
            return self.input_statement()
        elif self.current_token.type == TokenType.IDENTIFIER:
            name = self.current_token.value
            self.eat(TokenType.IDENTIFIER)
            self.eat(TokenType.ASSIGNMENT)
            value = self.expr()
            return Assignment(name, value)
        else:
            raise Exception(f'Invalid statement: {self.current_token.type}')

    def variable_decl(self) -> Union[VariableDecl, List[VariableDecl]]:
        """Parse a variable declaration"""
        self.eat(TokenType.DECLARE)
        declarations = []
        
        while True:
            name = self.current_token.value
            self.eat(TokenType.IDENTIFIER)
            
            # Optionally consume AS and type
            if self.current_token.type == TokenType.AS:
                self.eat(TokenType.AS)
                type_name = self.current_token.value
                self.eat(TokenType.IDENTIFIER)  # Assuming type is an identifier
            else:
                type_name = None
            
            if self.current_token.type == TokenType.ASSIGNMENT:
                self.eat(TokenType.ASSIGNMENT)
                value = self.expr()
            else:
                value = None
            
            declarations.append(VariableDecl(name, value))
            
            if self.current_token.type != TokenType.COMMA:
                break
            self.eat(TokenType.COMMA)
        
        return declarations[0] if len(declarations) == 1 else declarations

    def comparison(self):
        node = self.expr()
        while self.current_token.type in (
            TokenType.EQUALS, TokenType.NOT_EQUALS,
            TokenType.GREATER_THAN, TokenType.LESS_THAN,
            TokenType.GREATER_EQUALS, TokenType.LESS_EQUALS
        ):
            token = self.current_token
            self.eat(token.type)
            node = BinaryOp(left=node, op=token.type, right=self.expr())
        return node

    def if_statement(self) -> IfStatement:
        """Parse an if statement"""
        self.eat(TokenType.IF)
        condition = self.comparison()
        self.eat(TokenType.THEN)
        
        body = []
        while self.current_token.type not in (TokenType.ELSE, TokenType.END):
            body.append(self.statement())
            
        else_body = None
        if self.current_token.type == TokenType.ELSE:
            self.eat(TokenType.ELSE)
            else_body = []
            while self.current_token.type != TokenType.END:
                else_body.append(self.statement())
                
        self.eat(TokenType.END)
        return IfStatement(condition, body, else_body)

    def for_loop(self) -> ForLoop:
        """Parse a for loop"""
        self.eat(TokenType.FOR)
        var = self.current_token.value
        self.eat(TokenType.IDENTIFIER)
        self.eat(TokenType.ASSIGNMENT)
        start = self.expr()
        self.eat(TokenType.TO)
        end = self.expr()
        self.eat(TokenType.DO)
        
        body = []
        while self.current_token.type != TokenType.END:
            body.append(self.statement())
            
        self.eat(TokenType.END)
        return ForLoop(var, start, end, body)

    def print_statement(self) -> PrintStatement:
        """Parse a print statement"""
        self.eat(TokenType.PRINT)
        value = self.expr()
        return PrintStatement(value)

    def input_statement(self) -> InputStatement:
        """Parse an input statement"""
        self.eat(TokenType.INPUT)
        var = self.current_token.value
        self.eat(TokenType.IDENTIFIER)
        return InputStatement(var)

    def expr(self) -> Union[BinaryOp, Token]:
        """Parse an expression"""
        node = self.term()
        
        while self.current_token.type in (TokenType.PLUS, TokenType.MINUS):
            token = self.current_token
            if token.type == TokenType.PLUS:
                self.eat(TokenType.PLUS)
            elif token.type == TokenType.MINUS:
                self.eat(TokenType.MINUS)
            node = BinaryOp(left=node, op=token.type, right=self.term())
            
        return node

    def term(self) -> Union[BinaryOp, Token]:
        """Parse a term"""
        node = self.factor()
        
        while self.current_token.type in (TokenType.MULTIPLY, TokenType.DIVIDE, TokenType.MODULO):
            token = self.current_token
            if token.type == TokenType.MULTIPLY:
                self.eat(TokenType.MULTIPLY)
            elif token.type == TokenType.DIVIDE:
                self.eat(TokenType.DIVIDE)
            elif token.type == TokenType.MODULO:
                self.eat(TokenType.MODULO)
            node = BinaryOp(left=node, op=token.type, right=self.factor())
            
        return node

    def factor(self) -> Union[BinaryOp, Token]:
        """Parse a factor"""
        token = self.current_token
        
        if token.type == TokenType.NUMBER:
            self.eat(TokenType.NUMBER)
            return token
        elif token.type == TokenType.STRING:
            self.eat(TokenType.STRING)
            return token
        elif token.type == TokenType.IDENTIFIER:
            self.eat(TokenType.IDENTIFIER)
            return token
        elif token.type == TokenType.LPAREN:
            self.eat(TokenType.LPAREN)
            node = self.expr()
            self.eat(TokenType.RPAREN)
            return node
        else:
            raise Exception(f'Invalid factor: {token.type}')

if __name__ == '__main__':
    sample_code = """
    DECLARE x
    DECLARE y
    x = 10
    y = 20
    IF x < y THEN
        PRINT x
    ELSE
        PRINT y
    END
    """
    lexer = Lexer(sample_code)
    parser = Parser(lexer)
    ast = parser.program()
    print("\nParse Tree:")
    print_ast(ast) 
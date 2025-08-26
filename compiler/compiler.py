from .lexer import Lexer
from .parser import Parser
from .symbol_table import SemanticAnalyzer
from .codegen import CodeGenerator

class Compiler:
    def __init__(self):
        self.lexer = None
        self.parser = None
        self.semantic_analyzer = SemanticAnalyzer()
        self.code_generator = CodeGenerator()

    def compile(self, source_code: str) -> str:
        """Compile source code to C"""
        # Lexical analysis
        self.lexer = Lexer(source_code)
        
        # Parsing
        self.parser = Parser(self.lexer)
        ast = self.parser.program()
        
        # Semantic analysis
        self.semantic_analyzer.visit(ast)
        
        # Code generation
        return self.code_generator.visit(ast)

def compile_to_c(source_code: str) -> str:
    """Helper function to compile source code to C"""
    compiler = Compiler()
    return compiler.compile(source_code) 
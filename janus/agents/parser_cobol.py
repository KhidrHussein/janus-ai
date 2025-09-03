"""
COBOL Parser using ANTLR4 - Fixed Version
"""
import logging
from pathlib import Path
from typing import Dict, Any, List, Optional
import re
import os
import json

from antlr4 import FileStream, CommonTokenStream, ParseTreeWalker, ParseTreeListener
from antlr4.error.ErrorListener import ErrorListener
from antlr4 import InputStream
from antlr4.tree.Tree import TerminalNode

# Import generated parser and lexer
from janus.parsers.cobol.antlr.generated.COBOL85Lexer import COBOL85Lexer
from janus.parsers.cobol.antlr.generated.COBOL85Parser import COBOL85Parser
from janus.parsers.cobol.antlr.generated.COBOL85Parser import *


# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class COBOLParserListener(ParseTreeListener):
    """A listener to build the AST and symbol table from the parse tree."""

    def __init__(self):
        self.ast: Dict[str, Any] = {"program_id": None, "data_division": {}, "procedure_division": {}}
        self.symbols: Dict[str, Any] = {}
        self.current_division = None
        self.current_section = None
        self.current_procedure = None
        self.data_stack = []

    def enterEveryRule(self, ctx):
        rule_name = COBOL85Parser.ruleNames[ctx.getRuleIndex()]

        if rule_name == 'identificationDivision':
            self.current_division = 'identificationDivision'
        elif rule_name == 'dataDivision':
            self.current_division = 'dataDivision'
        elif rule_name == 'procedureDivisionUsing':
            self.current_division = 'procedureDivision'
        elif rule_name == 'procedureDivision' and not ctx.children:
            self.current_division = 'procedureDivision'

    def exitEveryRule(self, ctx):
        rule_name = COBOL85Parser.ruleNames[ctx.getRuleIndex()]
        
        if rule_name == 'identificationDivision' or \
           rule_name == 'dataDivision' or \
           rule_name == 'procedureDivisionUsing' or \
           rule_name == 'procedureDivision':
            self.current_division = None

    def visitTerminal(self, node: TerminalNode):
        """Processes terminal nodes (tokens)."""
        token = node.symbol
        if token.type == COBOL85Lexer.LITERAL:
            text = token.text.replace('"', '')
            if self.current_division == 'identificationDivision' and self.ast['program_id'] is None:
                self.ast['program_id'] = text
        elif token.type == COBOL85Lexer.NUMERIC_LITERAL:
            pass

    def enterDataDescriptionEntry(self, ctx: COBOL85Parser.DataDescriptionEntryContext):
        """Processes data description entries."""
        level = ctx.integerLiteral().getText()
        data_name_ctx = ctx.dataName()
        if data_name_ctx:
            name = data_name_ctx.getText()
            pic_clause = ctx.pictureClause()
            if pic_clause:
                pic_text = pic_clause.getText()
                data_type = self.get_type_from_pic(pic_text)
                self.symbols[name] = {'level': int(level), 'pic': pic_text, 'type': data_type}
        
    def get_type_from_pic(self, picture: str) -> str:
        """Determines data type from PIC clause."""
        if not picture:
            return 'unknown'
        
        pic_upper = picture.upper()
        
        # Remove parentheses and repetition indicators
        pic_clean = re.sub(r'\([0-9]+\)', '', pic_upper)
        
        # Check for numeric types
        if '9' in pic_clean:
            if 'V' in pic_clean:
                return 'decimal'
            return 'numeric'
        
        # Check for string types
        if 'X' in pic_clean or 'A' in pic_clean:
            return 'string'
        
        # Check for signed numeric
        if 'S' in pic_clean and '9' in pic_clean:
            return 'signed-numeric'
        
        # Default to string for unknown types
        return 'string'

class COBOLParser:
    """COBOL Parser using ANTLR4."""
    
    def __init__(self):
        """Initialize the COBOL parser."""
        self.lexer = None
        self.parser = None
        self.tree = None
        self.walker = ParseTreeWalker()

    class StderrListener(ErrorListener):
        def syntaxError(self, recognizer, offendingSymbol, line, column, msg, e):
            raise ValueError(f"COBOL Syntax Error: {msg} at line {line}, column {column}")

    def parse_file(self, file_path: str) -> Dict[str, Any]:
        """Parse a COBOL file and return the AST and symbols."""
        try:
            input_stream = FileStream(file_path)
            self.lexer = COBOL85Lexer(input_stream)
            self.lexer.removeErrorListeners()
            self.lexer.addErrorListener(self.StderrListener())

            stream = CommonTokenStream(self.lexer)
            self.parser = COBOL85Parser(stream)
            self.parser.removeErrorListeners()
            self.parser.addErrorListener(self.StderrListener())

            self.tree = self.parser.compilationUnit()
            
            listener = COBOLParserListener()
            self.walker.walk(listener, self.tree)

            # Update AST with symbols
            ast = listener.ast
            ast['symbols'] = listener.symbols

            return ast

        except Exception as e:
            return {'error': str(e)}
            
    def parse_string(self, code: str, source_name: str = "<string>") -> Dict[str, Any]:
        """Parse a string containing COBOL code."""
        try:
            # Fix: Pass only the code to the InputStream constructor
            input_stream = InputStream(code)
            self.lexer = COBOL85Lexer(input_stream)
            self.lexer.removeErrorListeners()
            self.lexer.addErrorListener(self.StderrListener())

            stream = CommonTokenStream(self.lexer)
            self.parser = COBOL85Parser(stream)
            self.parser.removeErrorListeners()
            self.parser.addErrorListener(self.StderrListener())

            self.tree = self.parser.compilationUnit()
            
            listener = COBOLParserListener()
            self.walker.walk(listener, self.tree)

            # Update AST with symbols
            ast = listener.ast
            ast['symbols'] = listener.symbols

            return ast
        except Exception as e:
            return {'error': str(e)}


class COBOLParserAgent:
    """
    Agent responsible for parsing COBOL code and generating an AST and symbol table.
    """
    def __init__(self):
        self.parser = COBOLParser()

    def parse_file(self, file_path: Path) -> Dict[str, Any]:
        """Parse a COBOL file."""
        return self.parser.parse_file(str(file_path))

    def parse_string(self, code: str, source_name: str = "<string>") -> Dict[str, Any]:
        """Parse a string of COBOL code."""
        return self.parser.parse_string(code, source_name)

    def parse_task(self, task) -> Dict[str, Any]:
        """
        Parses the COBOL code from a TranslationTask.
        """
        from janus.orchestrator.contracts import TranslationTask
        if not isinstance(task, TranslationTask):
            raise TypeError("Input must be a TranslationTask instance.")
        return self.parser.parse_string(task.source_code, task.source_path)


def parse_file(file_path: str) -> Dict[str, Any]:
    """
    Convenience function to parse a file.
    """
    return COBOLParserAgent().parse_file(Path(file_path))
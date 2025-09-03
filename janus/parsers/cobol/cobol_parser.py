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
from .antlr.generated.COBOL85Lexer import COBOL85Lexer
from .antlr.generated.COBOL85Parser import COBOL85Parser
from .antlr.generated.COBOL85Parser import *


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
            text = token.text.replace('\"', '')
            if self.current_division == 'identificationDivision' and self.ast['program_id'] is None:
                self.ast['program_id'] = text
        elif token.type == COBOL85Lexer.NUMERIC_LITERAL:
            pass

    def enterDataDescriptionEntry(self, ctx: COBOL85Parser.DataDescriptionEntryContext):
        """Processes data description entries."""
        level = ctx.integerLiteral().getText()
        data_name = ctx.dataName().getText() if ctx.dataName() else 'FILLER'
        self.data_stack.append({'level': level, 'name': data_name, 'children': []})
        
        parent = self.data_stack[-2] if len(self.data_stack) > 1 else None
        if parent:
            parent['children'].append(self.data_stack[-1])
        
        pic_clause = None
        if ctx.pictureClause():
            pic_clause = ctx.pictureClause().getText()

        self.symbols[data_name] = {
            'level': level,
            'pic': pic_clause,
            'type': self.infer_data_type(pic_clause),
        }

    def exitDataDescriptionEntry(self, ctx: COBOL85Parser.DataDescriptionEntryContext):
        """Exits a data description entry."""
        item = self.data_stack.pop()
        # Only add top-level items to the data_division AST
        if item['level'] == '01' or item['level'] == '77':
            self.ast['data_division'][item['name']] = item

    def enterParagraphName(self, ctx: COBOL85Parser.ParagraphNameContext):
        """Enters a paragraph, which we treat as a procedure."""
        para_name = ctx.getText()
        self.current_procedure = para_name
        self.ast['procedure_division'][self.current_procedure] = []

    def enterStatement(self, ctx: COBOL85Parser.StatementContext):
        """Processes a statement and adds it to the current procedure."""
        if not self.current_procedure:
            return  # Not in a procedure, likely in data division
            
        statement_text = ctx.getText()
        self.ast['procedure_division'][self.current_procedure].append(statement_text)

    def infer_data_type(self, picture: str) -> str:
        """
        Infer a data type based on the PICTURE clause.
        """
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

    # -----------------------------------------------------------------
    #  Robust pre-processor: distinguishes real indicator characters
    # -----------------------------------------------------------------
    def preprocess_cobol(self, content: str) -> str:
        """
        Prepare COBOL text for the ANTLR grammar by handling fixed-format lines.
        """
        lines = content.splitlines()
        preprocessed_lines = []
        
        for line in lines:
            line = line.replace('\r', '') # Handle CRLF
            
            # Identify fixed format lines and process them
            if len(line) >= 7:
                indicator_area = line[6]
                if indicator_area == '*':
                    # This is a comment, keep the whole line
                    preprocessed_lines.append(line.lstrip())
                elif indicator_area == '/':
                    # This is a form feed, keep the whole line
                    preprocessed_lines.append(line.lstrip())
                else:
                    # This is a regular code line, remove the sequence number (columns 1-6)
                    preprocessed_lines.append(line[6:].strip())
            else:
                # This is a free-format line or too short, keep it as is
                preprocessed_lines.append(line.strip())

        return "\n".join(preprocessed_lines)
        
    def _parse(self, input_stream: InputStream) -> Dict[str, Any]:
        """
        Internal method to parse an input stream and return AST and symbols.
        """
        self.lexer = COBOL85Lexer(input_stream)
        stream = CommonTokenStream(self.lexer)
        self.parser = COBOL85Parser(stream)
        
        # Add a custom error listener to capture syntax errors
        class MyErrorListener(ErrorListener):
            def __init__(self):
                super().__init__()
                self.error = None
            def syntaxError(self, recognizer, offendingSymbol, line, column, msg, e):
                self.error = f"Syntax Error: line {line}, column {column}: {msg}"

        error_listener = MyErrorListener()
        self.parser.removeErrorListeners()
        self.parser.addErrorListener(error_listener)
        
        self.tree = self.parser.startRule()
        
        if error_listener.error:
            logger.error(f"Parsing failed with error: {error_listener.error}")
            return {"error": error_listener.error}

        listener = COBOLParserListener()
        self.walker.walk(listener, self.tree)
        
        # Clean up the AST for better readability
        # Example: removing empty lists
        for key in list(listener.ast['procedure_division'].keys()):
            if not listener.ast['procedure_division'][key]:
                del listener.ast['procedure_division'][key]

        return {
            'program_id': listener.ast['program_id'],
            'ast': listener.ast,
            'symbols': listener.symbols
        }

    def parse_file(self, file_path: str) -> Dict[str, Any]:
        """
        Parse a COBOL file and return the AST and symbols.
        
        Args:
            file_path: Path to the COBOL source file
            
        Returns:
            Dictionary containing the AST and symbols
        """
        if not os.path.exists(file_path):
            return {"error": f"File not found: {file_path}"}
            
        input_stream = FileStream(file_path)
        return self._parse(input_stream)


    def parse_string(self, code: str, source_name: str = "<string>") -> Dict[str, Any]:
        """
        Parse a string containing COBOL code.
        ...
        """
        # The fix is here: pass only the code to InputStream
        input_stream = InputStream(code)
        # The source_name is a parameter for the InputStream constructor, but the ANTLR
        # Python runtime's InputStream doesn't support it directly.
        return self._parse(input_stream)


def infer_data_type(picture: str) -> str:
    """
    Infer a data type based on the PICTURE clause.
    """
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


def parse_cobol_file(file_path: str) -> Dict[str, Any]:
    """
    Parse a COBOL file and return the AST and symbols.
    
    Args:
        file_path: Path to the COBOL source file
        
    Returns:
        Dictionary containing the AST and symbols
    """
    parser = COBOLParser()
    return parser.parse_file(file_path)


def parse_cobol_string(code: str, source_name: str = "<string>") -> Dict[str, Any]:
    """
    Parse a string containing COBOL code.
    
    Args:
        code: COBOL source code
        source_name: Name of the source (for error reporting)
        
    Returns:
        Dictionary containing the AST and symbols
    """
    parser = COBOLParser()
    
    # Pre-process the code to handle fixed-format COBOL
    preprocessed_code = parser.preprocess_cobol(code)
    
    # Parse the pre-processed code
    return parser.parse_string(preprocessed_code, source_name)
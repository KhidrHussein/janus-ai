#!/usr/bin/env python3
"""
Test script for the ANTLR-based COBOL parser.
"""
import sys
from pathlib import Path
from antlr4.error.ErrorListener import ErrorListener as BaseErrorListener

# Add the project root and generated parser to the Python path
project_root = Path(__file__).parent
sys.path.append(str(project_root))
sys.path.append(str(project_root / "janus" / "parsers" / "cobol" / "antlr" / "generated"))

def test_cobol_file(file_path):
    """Test parsing a COBOL file with the ANTLR parser."""
    from antlr4 import FileStream, CommonTokenStream, InputStream, Token
    
    # Import the generated parser files
    try:
        from janus.parsers.cobol.antlr.generated.COBOL85Lexer import COBOL85Lexer
        from janus.parsers.cobol.antlr.generated.COBOL85Parser import COBOL85Parser
        from janus.parsers.cobol.antlr.generated.COBOL85ParserListener import COBOL85ParserListener
    except ImportError as e:
        print(f"Error importing generated parser: {e}")
        print("Make sure you've run 'python generate_parser.py' first")
        return False
    
    print(f"\n{'='*80}")
    print(f"Testing file: {file_path}")
    print("="*80)
    
    try:
        # Read the input file with fixed format handling
        with open(file_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        
        # Process COBOL fixed format (columns 1-6 sequence, 7 indicator, 8-72 code)
        processed_lines = []
        continuation = False
        
        for line in lines:
            # Handle empty lines
            if not line.strip():
                if not continuation:  # Only add empty lines if not in continuation
                    processed_lines.append('')
                continue
                
            # Get content without sequence numbers (cols 1-6)
            content = line[6:] if len(line) > 6 else line
            
            # Handle indicator area (column 7) if present
            indicator = ' '  # Default to space (continuation)
            if content:
                indicator = content[0]
                content = content[1:].lstrip()  # Remove indicator and leading spaces
            
            # Handle different indicator types
            if indicator == '*':  # Comment line
                continue
            elif indicator == '-':  # Continuation line
                if processed_lines:
                    # Append to previous line without space
                    processed_lines[-1] = processed_lines[-1].rstrip() + content.lstrip()
                    continuation = True
                continue
            elif indicator == '/':  # Page break
                processed_lines.append('')
                continue
                
            # Handle normal line
            if continuation:
                # If previous line was continued, ensure proper spacing
                if processed_lines and processed_lines[-1] and not processed_lines[-1].endswith(' '):
                    processed_lines[-1] += ' ' + content.lstrip()
                else:
                    processed_lines[-1] += content.lstrip()
            else:
                processed_lines.append(content.strip())
            
            continuation = False
        
        # Join lines with proper spacing and ensure period at end of sentences
        input_text = '\n'.join(processed_lines).upper()
        
        # Ensure proper spacing around periods and other delimiters
        input_text = input_text.replace('.', ' . ').replace('  ', ' ').replace(' . ', '. ').strip()
        
        # Add missing spaces after keywords
        keywords = ['DIVISION', 'SECTION', 'PIC', 'VALUE', 'OCCURS', 'TIMES',
                   'PROGRAM-ID', 'WORKING-STORAGE', 'PROCEDURE', 'DISPLAY',
                   'STOP RUN', 'MOVE', 'TO', 'FROM', 'USING', 'GIVING']
        
        for keyword in keywords:
            input_text = input_text.replace(keyword, f' {keyword} ')
        input_stream = InputStream(input_text)
        
        # Create lexer and token stream
        lexer = COBOL85Lexer(input_stream)
        lexer.removeErrorListeners()
        stream = CommonTokenStream(lexer)
        
        # Create parser
        parser = COBOL85Parser(stream)
        parser.removeErrorListeners()
        
        # Add error listener to collect errors
        error_listener = CobolErrorListener()
        parser.addErrorListener(error_listener)
        
        # Start parsing from the compilationUnit rule
        tree = parser.compilationUnit()
        
        # Print parse results
        print("\nParse Results:")
        print("-" * 40)
        print(f"File processed: {file_path}")
        print(f"Number of tokens: {stream.getNumberOfOnChannelTokens()}")
        print(f"Parse tree depth: {get_tree_depth(tree, 0)}")
        
        # Print errors if any
        if hasattr(parser, 'getNumberOfSyntaxErrors') and parser.getNumberOfSyntaxErrors() > 0:
            print(f"\nFound {len(error_listener.errors)} syntax errors:")
            for i, error in enumerate(error_listener.errors, 1):
                # Get the line content for better error context
                line_num = error['line']
                line_content = lines[line_num - 1].strip() if line_num <= len(lines) else ""
                
                print(f"\n  {i}. Line {line_num}:{error['column']} - {error['msg']}")
                print(f"     {line_content}")
                print("     " + " " * (error['column'] - 1) + "^")
        else:
            print("No syntax errors found!")
        
        # Print program information
        print("\nProgram Structure:")
        print("-" * 40)
        
        # Print divisions and sections
        divisions = []
        for child in tree.getChildren():
            if hasattr(child, 'getText'):
                text = child.getText().strip()
                if 'DIVISION' in text or 'SECTION' in text or 'PROGRAM-ID' in text:
                    print(f"- {text}")
        
        # Print first 20 tokens as a sample
        print("\nFirst 20 tokens:")
        print("-" * 40)
        for i, token in enumerate(stream.tokens[:20]):
            if token.type != -1:  # Skip EOF token
                token_name = COBOL85Lexer.symbolicNames[token.type] if token.type < len(COBOL85Lexer.symbolicNames) else str(token.type)
                print(f"{token.type:4} {token_name:<20} '{token.text}'")
        
        return True
        
    except Exception as e:
        print(f"Error parsing {file_path}: {e}")
        import traceback
        traceback.print_exc()
        return False

class CobolErrorListener(BaseErrorListener):
    def __init__(self):
        super().__init__()
        self.errors = []
    
    def syntaxError(self, recognizer, offendingSymbol, line, column, msg, e):
        self.errors.append({
            'line': line,
            'column': column,
            'msg': msg,
            'symbol': str(offendingSymbol)
        })

def get_tree_depth(node, current_depth):
    """Calculate the depth of the parse tree."""
    if not hasattr(node, 'children') or not node.children:
        return current_depth
    return max((get_tree_depth(child, current_depth + 1) for child in node.children), default=current_depth)

def main():
    # Test with the sample COBOL files
    samples_dir = Path("samples/cobol")
    if not samples_dir.exists():
        print(f"Error: Samples directory not found at {samples_dir}")
        return 1
    
    # Process each COBOL file in the samples directory
    success_count = 0
    total_count = 0
    
    for cobol_file in samples_dir.glob("*.cob"):
        if test_cobol_file(cobol_file):
            success_count += 1
        total_count += 1
    
    print(f"\n{'='*80}")
    print(f"Test Results: {success_count} out of {total_count} files parsed successfully")
    print("="*80)
    
    return 0 if success_count == total_count else 1

if __name__ == "__main__":
    sys.exit(main())

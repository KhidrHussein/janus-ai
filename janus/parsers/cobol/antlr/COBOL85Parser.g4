parser grammar COBOL85Parser;

options { tokenVocab=COBOL85Lexer; }

startRule: compilationUnit EOF;

compilationUnit
    : identificationDivision environmentDivision? dataDivision? procedureDivision? programEnd
    ;

// Identification Division
identificationDivision
    : IDENTIFICATION DIVISION DOT
      programIdParagraph
      (authorParagraph | installationParagraph | dateWrittenParagraph | dateCompiledParagraph | securityParagraph)*
    ;

programIdParagraph
    : PROGRAM_ID DOT programName (IS? (COMMON | INITIAL | LIBRARY | DEFINITION | RECURSIVE) PROGRAM?)* DOT
    ;

programName: identifier;

authorParagraph: AUTHOR DOT (identifier DOT | NONNUMERICLITERAL DOT | UNKNOWN* DOT)?;
installationParagraph: INSTALLATION DOT (identifier DOT | NONNUMERICLITERAL DOT | UNKNOWN* DOT)?;
dateWrittenParagraph: DATE_WRITTEN DOT (identifier DOT | NONNUMERICLITERAL DOT | UNKNOWN* DOT)?;
dateCompiledParagraph: DATE_COMPILED DOT (identifier DOT | NONNUMERICLITERAL DOT | UNKNOWN* DOT)?;
securityParagraph: SECURITY DOT (identifier DOT | NONNUMERICLITERAL DOT | UNKNOWN* DOT)?;

// Environment Division
environmentDivision
    : ENVIRONMENT DIVISION DOT
      (configurationSection | inputOutputSection)*
    ;

configurationSection
    : CONFIGURATION SECTION DOT
      (sourceComputerParagraph | objectComputerParagraph | specialNamesParagraph | repositoryParagraph)*
    ;

sourceComputerParagraph: SOURCE_COMPUTER DOT computerClause* DOT;
objectComputerParagraph: OBJECT_COMPUTER DOT computerClause* DOT;
repositoryParagraph: REPOSITORY DOT;

computerClause
    : MEMORY SIZE? NUMERICLITERAL* (WORDS | CHARACTERS | MODULES)?
    | DISPLAY
    | ALPHABETIC
    ;

specialNamesParagraph: SPECIAL_NAMES DOT specialNamesClause* DOT;

specialNamesClause
    : specialNameIs identifier
    | CURRENCY SIGN IS? (literal | identifier)
    | CLASS identifier IS? literal+
    | ALPHABET identifier IS? ALPHABETIC (STANDARD_1 | STANDARD_2 | EBCDIC | ASCII | NATIVE)?
      (THROUGH literal)? (literal THROUGH literal)+
    ;

specialNameIs: (CONSOLE | SYSIN | SYSOUT | C01 | C02 | C03 | C04 | C05 | C06 | C07 | C08 | C09 | C10 | C11 | C12) IS?;

inputOutputSection
    : INPUT_OUTPUT SECTION DOT
      (fileControlParagraph | ioControlParagraph)?
    ;

fileControlParagraph
    : FILE_CONTROL DOT
      fileControlEntry*
    ;

fileControlEntry
    : SELECT (OPTIONAL)? fileName ASSIGN TO assignmentName
      (ORGANIZATION IS? organizationMode)?
      (ACCESS MODE IS? accessMode)?
      (RECORD KEY IS? recordKey)?
      (ALTERNATE RECORD KEY IS? alternateRecordKey)?
      (WITH DUPLICATES)?
      (PASSWORD IS? password)?
      (FILE STATUS IS? fileStatus)?
      DOT
    ;

fileName: identifier;
assignmentName: identifier;
organizationMode: SEQUENTIAL | INDEXED | RELATIVE;
accessMode: SEQUENTIAL | RANDOM | DYNAMIC;
recordKey: identifier;
alternateRecordKey: identifier;
password: identifier;
fileStatus: identifier;

ioControlParagraph
    : IO_CONTROL DOT
      (runcellClause | multipleFileClause | sameAreaClause)*
    ;

runcellClause: RUNCELLEVEN DOT;
multipleFileClause: MULTIPLE FILE TAPE CONSOLE?;
sameAreaClause: SAME AREA FOR identifier+;

// Data Division
dataDivision
    : DATA DIVISION DOT
      (fileSection | workingStorageSection | localStorageSection | linkageSection)*
    ;

fileSection
    : FILE SECTION DOT
      fileDescriptionEntry*
    ;

fileDescriptionEntry
    : FD fileName
      (BLOCK CONTAINS (integerLiteral | identifier)? RECORDS? (TO (integerLiteral | identifier) RECORDS?)?)?
      (RECORD CONTAINS (integerLiteral | identifier)? CHARACTERS? (TO (integerLiteral | identifier) CHARACTERS?)?)?
      (RECORDING MODE IS? (F | V | U))?
      (LABEL RECORDS IS? (STANDARD | OMITTED))?
      (VALUE OF identifier IS? (literal | identifier))?
      (DATA RECORD IS? dataName+)?
      (LINAGE IS? (integerLiteral | identifier) LINES? (WITH FOOTING AT (integerLiteral | identifier))? (LINES AT TOP (integerLiteral | identifier))? (LINES AT BOTTOM (integerLiteral | identifier))?)?
      (REPORT IS? reportName+)?
      DOT
    ;

reportName: identifier;

workingStorageSection
    : WORKING_STORAGE SECTION DOT
      dataDescriptionEntry*
    ;

localStorageSection
    : LOCAL_STORAGE SECTION DOT
      dataDescriptionEntry*
    ;

linkageSection
    : LINKAGE SECTION DOT
      dataDescriptionEntry*
    ;

dataDescriptionEntry
    : dataDescriptionEntryFormat1
    | dataDescriptionEntryFormat2
    | dataDescriptionEntryFormat3
    ;

// Main data description format
dataDescriptionEntryFormat1
    : levelNumber (dataName | FILLER)?
      (REDEFINES identifier)?
      (pictureClause)?
      (usageClause)?
      (valueClause)?
      (occursClause)?
      (signClause)?
      (syncClause)?
      (justifiedClause)?
      (blankClause)?
      (indexedClause)?
      DOT
    ;

// Simplified format for level 77 and 88
dataDescriptionEntryFormat2
    : LEVEL_NUMBER_77 dataName
      (pictureClause)?
      (usageClause)?
      (valueClause)?
      DOT
    ;

// Condition names (level 88)
dataDescriptionEntryFormat3
    : LEVEL_NUMBER_88 dataName
      (VALUE IS? | VALUES ARE?)
      (literal | identifier) (THROUGH literal)?
      (COMMA (literal | identifier) (THROUGH literal)?)*
      DOT
    ;

// Clause definitions
pictureClause: (PICTURE | PIC) IS? pictureString;
pictureString: PICTURE_STRING | NONNUMERICLITERAL;

usageClause: USAGE IS? usageType;

usageType
    : COMPUTATIONAL | COMP
    | DISPLAY
    | INDEX
    | POINTER
    | BINARY
    ;

valueClause: VALUE IS? literal;

occursClause
    : OCCURS integerLiteral TIMES?
      (DEPENDING ON identifier)?
      (ASCENDING KEY IS? identifier+)?
      (DESCENDING KEY IS? identifier+)?
    ;

signClause: SIGN IS? (LEADING | TRAILING) (SEPARATE CHARACTER)?;
syncClause: (SYNCHRONIZED | SYNC) (LEFT | RIGHT)?;
justifiedClause: (JUSTIFIED | JUST) RIGHT?;
blankClause: BLANK WHEN ZERO;
indexedClause: INDEXED BY identifier+;

dataName: identifier;
levelNumber: LEVEL_NUMBER_01 | LEVEL_NUMBER_77 | LEVEL_NUMBER_88 | LEVEL_NUMBER;

// Procedure Division
procedureDivision
    : PROCEDURE DIVISION DOT
      (USING identifier+)?
      (DECLARATIVES DOT sectionDeclarative* END DECLARATIVES DOT)?
      (section | paragraph)*
    ;

sectionDeclarative
    : sectionName SECTION DOT
      USE FOR? (BEFORE | AFTER) (STANDARD | EXCEPTION) (BEGINNING | ENDING) (INPUT | OUTPUT | IO) (identifier | ALL | TRANSACTION)?
      paragraph+
    ;

section
    : sectionName SECTION DOT
      paragraph*
    ;

sectionName: identifier;

paragraph
    : paragraphName DOT
      statement*
    ;

paragraphName: identifier;

// Statements
statement
    : addStatement
    | callStatement
    | closeStatement
    | computeStatement
    | continueStatement
    | deleteStatement
    | displayStatement
    | divideStatement
    | evaluateStatement
    | exitStatement
    | gobackStatement
    | ifStatement
    | initializeStatement
    | inspectStatement
    | moveStatement
    | multiplyStatement
    | openStatement
    | performStatement
    | readStatement
    | returnStatement
    | rewriteStatement
    | searchStatement
    | setStatement
    | sortStatement
    | startStatement
    | stopStatement
    | stringStatement
    | subtractStatement
    | unstringStatement
    | writeStatement
    | nextSentence
    ;

addStatement: ADD (identifier | literal)+ TO identifier+ (GIVING identifier+)? DOT;
callStatement: CALL (identifier | literal) (USING (BY (CONTENT | REFERENCE | VALUE))? identifier+)? (ON EXCEPTION statement+)? (END_CALL)? DOT;
closeStatement: CLOSE identifier+ DOT;
computeStatement: COMPUTE identifier EQUAL expression DOT;
continueStatement: CONTINUE DOT;
deleteStatement: DELETE identifier RECORD? (INVALID KEY statement+)? (NOT INVALID KEY statement+)? DOT;
displayStatement: DISPLAY (identifier | literal)+ DOT;
divideStatement: DIVIDE (identifier | literal) (BY | INTO) (identifier | literal) (GIVING identifier)? (REMAINDER identifier)? DOT;
evaluateStatement: EVALUATE identifier (WHEN literal statement+)* (WHEN OTHER statement+)? (END_EVALUATE)? DOT;
exitStatement: EXIT DOT;
gobackStatement: GOBACK DOT;
ifStatement: IF condition THEN? statement+ (ELSE statement+)? (END_IF)? DOT;
initializeStatement: INITIALIZE identifier+ (REPLACING (ALPHABETIC | ALPHANUMERIC | NUMERIC) DATA BY (identifier | literal))? DOT;
inspectStatement: INSPECT identifier 
    (TALLYING identifier FOR (CHARACTERS | ALL | LEADING | FIRST) (identifier | literal)+ (AFTER INITIAL (identifier | literal))?)*
    (REPLACING (ALL | LEADING | FIRST | CHARACTERS) (identifier | literal)+ BY (identifier | literal) (AFTER INITIAL (identifier | literal))?)*
    DOT;
moveStatement: MOVE (identifier | literal) TO identifier+ DOT;
multiplyStatement: MULTIPLY (identifier | literal) BY identifier+ (GIVING identifier+)? DOT;
openStatement: OPEN (INPUT identifier+)? (OUTPUT identifier+)? (IO identifier+)? (EXTEND identifier+)? DOT;
performStatement: PERFORM (paragraphName | sectionName) (THRU (paragraphName | sectionName))? 
    ((integerLiteral | identifier) TIMES)? 
    (UNTIL condition)? 
    DOT;
readStatement: READ identifier NEXT? RECORD? (INTO identifier)? (KEY IS? identifier)? 
    (AT END statement+)? (NOT AT END statement+)? DOT;
returnStatement: RETURN identifier RECORD? (INTO identifier)? (AT END statement+)? DOT;
rewriteStatement: REWRITE identifier (FROM identifier)? DOT;
searchStatement: SEARCH identifier (VARYING identifier)? (AT END statement+)? (WHEN condition statement+)+ DOT;
setStatement: SET identifier+ TO (identifier | literal)+ DOT;
sortStatement: SORT identifier (ON (ASCENDING | DESCENDING) KEY identifier+)+ USING identifier+ GIVING identifier+ DOT;
startStatement: START identifier KEY IS? relationalOperator identifier (INVALID KEY statement+)? (NOT INVALID KEY statement+)? DOT;
stopStatement: STOP RUN DOT;
stringStatement: STRING (identifier | literal)+ DELIMITED BY (identifier | literal) INTO identifier DOT;
subtractStatement: SUBTRACT (identifier | literal)+ FROM identifier+ (GIVING identifier+)? DOT;
unstringStatement: UNSTRING identifier DELIMITED BY (identifier | literal) INTO identifier+ DOT;
writeStatement: WRITE identifier (FROM identifier)? DOT;
nextSentence: NEXT SENTENCE DOT;

// Expressions
expression
    : expression (PLUSCHAR | MINUSCHAR | ASTERISK | SLASH) expression
    | identifier
    | literal
    | LPAREN expression RPAREN
    ;

// Conditions
condition
    : NOT? (identifier | literal) (relationalOperator (identifier | literal))?
    | NOT? (identifier | literal) IS? (NOT? (NUMERIC | ALPHABETIC | ALPHABETIC_UPPER | ALPHABETIC_LOWER | POSITIVE | NEGATIVE | ZERO))?
    | condition (AND | OR) condition
    | LPAREN condition RPAREN
    ;

relationalOperator
    : EQUAL | LESSTHAN | GREATER
    ;

// Generic Rules
identifier: IDENTIFIER;
literal: NONNUMERICLITERAL | NUMERICLITERAL;
integerLiteral: NUMERICLITERAL;

programEnd: END PROGRAM programName DOT;
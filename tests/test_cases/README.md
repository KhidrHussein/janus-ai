# Test Case Format

Each test case is a directory containing the following files:

```
test_case_name/
├── input.cob           # Input COBOL program
├── expected_output.java # Expected Java output
├── test_cases.json     # Test input/output pairs
└── README.md           # Test case description (optional)
```

## Test Case Format (test_cases.json)

```json
{
  "test_cases": [
    {
      "name": "Test Case 1",
      "description": "Simple addition test",
      "input": {
        "WS-NUM1": 5,
        "WS-NUM2": 3
      },
      "expected_output": {
        "WS-RESULT": 8
      }
    },
    {
      "name": "Test Case 2",
      "description": "Test with string input",
      "input": {
        "WS-NAME": "John"
      },
      "expected_output": {
        "WS-GREETING": "Hello, John"
      }
    }
  ]
}
```

## Example Test Case

### input.cob
```cobol
       IDENTIFICATION DIVISION.
       PROGRAM-ID. ADD-NUMBERS.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 WS-NUM1      PIC 9(5) VALUE 0.
       01 WS-NUM2      PIC 9(5) VALUE 0.
       01 WS-RESULT    PIC 9(6) VALUE 0.
       
       PROCEDURE DIVISION.
       ACCEPT WS-NUM1.
       ACCEPT WS-NUM2.
       COMPUTE WS-RESULT = WS-NUM1 + WS-NUM2.
       DISPLAY 'RESULT: ' WS-RESULT.
       STOP RUN.
```

### expected_output.java
```java
public class AddNumbers {
    private int wsNum1 = 0;
    private int wsNum2 = 0;
    private int wsResult = 0;

    public void execute() {
        // Implementation of the COBOL logic
        wsResult = wsNum1 + wsNum2;
        System.out.println("RESULT: " + wsResult);
    }
    
    // Getters and setters for test cases
    public void setWsNum1(int value) { this.wsNum1 = value; }
    public void setWsNum2(int value) { this.wsNum2 = value; }
    public int getWsResult() { return wsResult; }
}
```

### test_cases.json
```json
{
  "test_cases": [
    {
      "name": "Simple Addition",
      "description": "Test adding two positive numbers",
      "input": {
        "wsNum1": 5,
        "wsNum2": 3
      },
      "expected_output": {
        "wsResult": 8
      }
    },
    {
      "name": "Zero Addition",
      "description": "Test adding zero to a number",
      "input": {
        "wsNum1": 5,
        "wsNum2": 0
      },
      "expected_output": {
        "wsResult": 5
      }
    }
  ]
}
```

## Running Tests

Tests can be executed using the test runner which will:
1. Compile the generated Java code
2. For each test case:
   - Set up the input values
   - Execute the test
   - Verify the output matches the expected values
   - Report any discrepancies

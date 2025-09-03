IDENTIFICATION DIVISION.
PROGRAM-ID. PAYROLL.
AUTHOR. G-Team.

   ENVIRONMENT DIVISION.
   CONFIGURATION SECTION.
   SOURCE-COMPUTER. IBM-PC.
   OBJECT-COMPUTER. IBM-PC.

   DATA DIVISION.
   WORKING-STORAGE SECTION.
  *------------------------------------------------------------------
  * Program Parameters and Control Variables
  *------------------------------------------------------------------
   01 WS-INPUT-DATA.
      05 WS-EMPLOYEE-ID            PIC 9(5).
      05 WS-EMPLOYEE-NAME          PIC X(30).
      05 WS-HOURS-WORKED           PIC 9(3)V99.
      05 WS-HOURLY-RATE            PIC 9(3)V99.

   01 WS-CALCULATION-DATA.
      05 WS-GROSS-PAY              PIC 9(7)V99.
      05 WS-REGULAR-PAY            PIC 9(7)V99.
      05 WS-OVERTIME-PAY           PIC 9(7)V99.
      05 WS-TAX-DEDUCTION          PIC 9(7)V99.
      05 WS-NET-PAY                PIC 9(7)V99.
      05 WS-TAX-RATE               PIC 9V99 VALUE 0.25.
      05 WS-OVERTIME-THRESHOLD     PIC 9(2) VALUE 40.

   01 WS-REPORT-LINE.
      05 WS-EMPLOYEE-ID-OUT        PIC 9(5).
      05 FILLER                    PIC X(3) VALUE SPACES.
      05 WS-EMPLOYEE-NAME-OUT      PIC X(30).
      05 FILLER                    PIC X(3) VALUE SPACES.
      05 WS-HOURS-WORKED-OUT       PIC Z(3).99.
      05 FILLER                    PIC X(3) VALUE SPACES.
      05 WS-HOURLY-RATE-OUT        PIC Z(3).99.
      05 FILLER                    PIC X(3) VALUE SPACES.
      05 WS-GROSS-PAY-OUT          PIC Z(7).99.
      05 FILLER                    PIC X(3) VALUE SPACES.
      05 WS-NET-PAY-OUT            PIC Z(7).99.

   01 WS-EOF-FLAG                   PIC X VALUE 'N'.
      88 END-OF-FILE                     VALUE 'Y'.

   PROCEDURE DIVISION.
   MAIN-LOGIC.
       PERFORM 1000-INITIALIZE.
       PERFORM 2000-PROCESS-RECORDS UNTIL END-OF-FILE.
       PERFORM 3000-TERMINATE.
       STOP RUN.

  *------------------------------------------------------------------
  * 1000-INITIALIZE
  * Initializes the program, sets up headers, etc.
  *------------------------------------------------------------------
   1000-INITIALIZE.
       DISPLAY "--------------------------------------------------".
       DISPLAY "               PAYROLL REPORT".
       DISPLAY "--------------------------------------------------".
       DISPLAY "ID    NAME                          HOURS   RATE    GROSS PAY   NET PAY".
       DISPLAY "--------------------------------------------------".
       MOVE 'N' TO WS-EOF-FLAG.
  * Assume a read from a file for the first record
  * For this sample, we'll hardcode some values
       MOVE 10001 TO WS-EMPLOYEE-ID.
       MOVE "JOHN DOE" TO WS-EMPLOYEE-NAME.
       MOVE 45.50 TO WS-HOURS-WORKED.
       MOVE 15.00 TO WS-HOURLY-RATE.
       MOVE 'N' TO WS-EOF-FLAG.

  *------------------------------------------------------------------
  * 2000-PROCESS-RECORDS
  * Main processing loop
  *------------------------------------------------------------------
   2000-PROCESS-RECORDS.
       PERFORM 2100-CALCULATE-PAY.
       PERFORM 2200-PRINT-REPORT-LINE.
  * Simulate reading the next record
       IF WS-EMPLOYEE-ID = 10001
           MOVE 10002 TO WS-EMPLOYEE-ID
           MOVE "JANE SMITH" TO WS-EMPLOYEE-NAME
           MOVE 38.00 TO WS-HOURS-WORKED
           MOVE 20.50 TO WS-HOURLY-RATE
       ELSE
           MOVE 'Y' TO WS-EOF-FLAG
       END-IF.

  *------------------------------------------------------------------
  * 2100-CALCULATE-PAY
  * Calculates gross and net pay based on hours and rate
  *------------------------------------------------------------------
   2100-CALCULATE-PAY.
       IF WS-HOURS-WORKED > WS-OVERTIME-THRESHOLD
           COMPUTE WS-REGULAR-PAY = WS-OVERTIME-THRESHOLD * WS-HOURLY-RATE
           COMPUTE WS-OVERTIME-PAY = (WS-HOURS-WORKED - WS-OVERTIME-THRESHOLD) *
                                      (WS-HOURLY-RATE * 1.5)
           ADD WS-REGULAR-PAY, WS-OVERTIME-PAY GIVING WS-GROSS-PAY
       ELSE
           COMPUTE WS-GROSS-PAY = WS-HOURS-WORKED * WS-HOURLY-RATE
       END-IF.
       COMPUTE WS-TAX-DEDUCTION = WS-GROSS-PAY * WS-TAX-RATE.
       SUBTRACT WS-TAX-DEDUCTION FROM WS-GROSS-PAY GIVING WS-NET-PAY.

  *------------------------------------------------------------------
  * 2200-PRINT-REPORT-LINE
  * Formats and displays one line of the report
  *------------------------------------------------------------------
   2200-PRINT-REPORT-LINE.
       MOVE WS-EMPLOYEE-ID TO WS-EMPLOYEE-ID-OUT.
       MOVE WS-EMPLOYEE-NAME TO WS-EMPLOYEE-NAME-OUT.
       MOVE WS-HOURS-WORKED TO WS-HOURS-WORKED-OUT.
       MOVE WS-HOURLY-RATE TO WS-HOURLY-RATE-OUT.
       MOVE WS-GROSS-PAY TO WS-GROSS-PAY-OUT.
       MOVE WS-NET-PAY TO WS-NET-PAY-OUT.
       DISPLAY WS-REPORT-LINE.

  *------------------------------------------------------------------
  * 3000-TERMINATE
  * Prints final messages and performs cleanup.
  *------------------------------------------------------------------
   3000-TERMINATE.
       DISPLAY "--------------------------------------------------".
       DISPLAY "END OF PAYROLL REPORT".
       DISPLAY "--------------------------------------------------".

       IDENTIFICATION DIVISION.
       PROGRAM-ID. HELLO-WORLD.
       AUTHOR. M-TECH-STUDENT.
       DATE-WRITTEN. TODAY.

       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 WS-MESSAGE    PIC X(30) VALUE 'Hello from COBOL Compiler!'.
       01 WS-COUNTER    PIC 9(3) VALUE 001.
       01 WS-NAME       PIC X(20) VALUE SPACES.

       PROCEDURE DIVISION.
       MAIN-LOGIC.
           DISPLAY 'COBOL Compiler Demo Program'.
           DISPLAY '============================'.
           DISPLAY WS-MESSAGE.
           DISPLAY 'Enter your name: ' WITH NO ADVANCING.
           ACCEPT WS-NAME.
           DISPLAY 'Hello, ' WS-NAME '!'.
           MOVE 42 TO WS-COUNTER.
           DISPLAY 'Counter value: ' WS-COUNTER.
           DISPLAY 'Program completed successfully.'.
           STOP RUN.

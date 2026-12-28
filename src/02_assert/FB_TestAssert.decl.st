(* Zero-third-party-dependency lightweight assertion helper for native IEC 61131-3 ST unit tests. *)
FUNCTION_BLOCK FB_TestAssert
VAR_INPUT
    xReset     : BOOL;
    xCond      : BOOL;
    sCaseName  : STRING(80);
END_VAR
VAR_OUTPUT
    iTotal     : INT;
    iPassed    : INT;
    iFailed    : INT;
    xAllPassed     : BOOL := TRUE;
    sFirstFail     : STRING(100) := 'NONE';
    iSkipped       : INT;
    udiDuration_Ms : UDINT;
END_VAR
VAR
    tStart : TIME;
END_VAR

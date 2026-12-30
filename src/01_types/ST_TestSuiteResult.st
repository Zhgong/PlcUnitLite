(* Result summary returned by FB_TestAssert.GetResult() for a single test suite. *)
TYPE ST_TestSuiteResult :
STRUCT
    (* Display name of the test suite (up to 32 characters). *)
    sName          : STRING(32);
    (* Total number of executed assertions (excluding skipped cases). *)
    iTotal         : INT;
    (* Number of passed assertions. *)
    iPassed        : INT;
    (* Number of failed assertions. *)
    iFailed        : INT;
    (* TRUE when iFailed = 0 (all executed assertions passed). *)
    xAllPassed     : BOOL;
    (* Diagnostic label of the first failed assertion, or 'NONE'. *)
    sFirstFail     : STRING(100) := 'NONE';
    (* ARGB status badge color used by Visu_PlcUnitPanel. *)
    dwColor        : DWORD := 16#FFDBEAFE;
    (* Number of skipped test cases recorded via Skip(). *)
    iSkipped       : INT := 0;
    (* Elapsed suite execution time in milliseconds. *)
    udiDuration_Ms : UDINT := 0;
END_STRUCT
END_TYPE

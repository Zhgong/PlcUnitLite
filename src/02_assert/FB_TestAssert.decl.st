(* Zero-third-party-dependency lightweight assertion helper for native IEC 61131-3 ST unit tests.

Typical usage inside a test suite method:
1. Call ``Reset()`` at the start of the suite.
2. Execute one or more ``Assert*()`` / ``Skip()`` methods.
3. Return ``GetResult('Suite Name')`` and pass it to ``FB_TestRunner.RecordSuiteResult()``.
*)
FUNCTION_BLOCK FB_TestAssert
VAR_INPUT
    (* Legacy body-call input: resets counters when TRUE. *)
    xReset         : BOOL;
    (* Legacy body-call input: condition evaluated by the FB body call. *)
    xCond          : BOOL;
    (* Legacy body-call input: diagnostic name recorded on failure. *)
    sCaseName      : STRING(80);
END_VAR
VAR_OUTPUT
    (* Total number of executed assertions since Reset() (excluding skips). *)
    iTotal         : INT;
    (* Number of passed assertions since Reset(). *)
    iPassed        : INT;
    (* Number of failed assertions since Reset(). *)
    iFailed        : INT;
    (* TRUE when no assertion has failed since Reset(). *)
    xAllPassed     : BOOL := TRUE;
    (* Name of the first failed assertion since Reset(), or 'NONE'. *)
    sFirstFail     : STRING(100) := 'NONE';
    (* Number of skipped cases recorded via Skip() since Reset(). *)
    iSkipped       : INT;
    (* Elapsed time in milliseconds captured when GetResult() is called. *)
    udiDuration_Ms : UDINT;
END_VAR
VAR
    tStart : TIME;
END_VAR

(* Non-blocking multi-cycle step, delay, timeout, and assertion helper for IEC 61131-3 ST E2E scenarios.

Calling ``Begin()`` sets ``eState := E_AsyncTestState.RUNNING`` and ``iStep := 1`` (1-indexed).
Use ``WaitUntil()``, ``Delay()``, ``AssertHold()``, and ``AssertNow()`` inside a ``CASE fbStep.iStep OF`` state machine,
and terminate with ``FinishPass()`` or ``Abort()``.
*)
FUNCTION_BLOCK FB_AsyncTestStep
VAR_OUTPUT
    (* Current lifecycle state of the scenario. *)
    eState            : E_AsyncTestState := E_AsyncTestState.IDLE;
    (* Current 1-indexed step number (set to 1 by Begin()). *)
    iStep             : INT := 0;
    (* Elapsed time spent in the current step in milliseconds. *)
    udiStepElapsed_Ms : UDINT := 0;
    (* Total executed assertions/waits in this scenario. *)
    iTotal            : INT := 0;
    (* Passed assertion/wait count in this scenario. *)
    iPassed           : INT := 0;
    (* Failed assertion/wait/timeout count in this scenario. *)
    iFailed           : INT := 0;
    (* Diagnostic label of the first failed step or timeout, or 'NONE'. *)
    sFirstFail        : STRING(100) := 'NONE';
END_VAR

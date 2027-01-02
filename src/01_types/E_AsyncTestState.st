(* Lifecycle state of a multi-cycle asynchronous E2E test scenario (FB_AsyncTestStep). *)
{attribute 'qualified_only'}
TYPE E_AsyncTestState :
(
    (* Scenario has not started yet. *)
    IDLE    := 0,
    (* Scenario is actively executing across PLC cycles. *)
    RUNNING := 1,
    (* Scenario completed all assertions and called FinishPass(). *)
    PASSED  := 2,
    (* Scenario failed an assertion, AssertHold(), or called Abort(). *)
    FAILED  := 3,
    (* Scenario exceeded the timeout supplied to WaitUntil(). *)
    TIMEOUT := 4
) := IDLE;
END_TYPE

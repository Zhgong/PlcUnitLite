(* Non-blocking multi-cycle step, delay, timeout, and assertion helper for IEC ST E2E scenarios. *)
FUNCTION_BLOCK FB_AsyncTestStep
VAR_OUTPUT
    eState            : E_AsyncTestState := E_AsyncTestState.IDLE;
    iStep             : INT := 0;
    udiStepElapsed_Ms : UDINT := 0;
    iTotal            : INT := 0;
    iPassed           : INT := 0;
    iFailed           : INT := 0;
    sFirstFail        : STRING(100) := 'NONE';
END_VAR

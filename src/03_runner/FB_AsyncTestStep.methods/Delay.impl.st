IF eState <> E_AsyncTestState.RUNNING THEN
    Delay := FALSE;
    RETURN;
END_IF

udiStepElapsed_Ms := udiStepElapsed_Ms + udiDt_Ms;
IF udiStepElapsed_Ms >= udiDelay_Ms THEN
    iStep := iStep + 1;
    udiStepElapsed_Ms := 0;
    Delay := TRUE;
ELSE
    Delay := FALSE;
END_IF

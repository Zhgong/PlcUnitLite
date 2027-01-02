IF eState <> E_AsyncTestState.RUNNING THEN
    AssertHold := FALSE;
    RETURN;
END_IF

IF NOT xCond THEN
    iTotal := iTotal + 1;
    iFailed := iFailed + 1;
    IF sFirstFail = 'NONE' THEN
        sFirstFail := Standard.CONCAT('HOLD FAIL: ', sLabel);
    END_IF
    eState := E_AsyncTestState.FAILED;
    AssertHold := FALSE;
    RETURN;
END_IF

udiStepElapsed_Ms := udiStepElapsed_Ms + udiCycle_Ms;
IF udiStepElapsed_Ms >= udiDuration_Ms THEN
    iTotal := iTotal + 1;
    iPassed := iPassed + 1;
    iStep := iStep + 1;
    udiStepElapsed_Ms := 0;
    AssertHold := TRUE;
ELSE
    AssertHold := FALSE;
END_IF

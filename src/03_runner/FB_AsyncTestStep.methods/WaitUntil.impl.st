IF eState <> E_AsyncTestState.RUNNING THEN
    WaitUntil := FALSE;
    RETURN;
END_IF

IF xCond THEN
    iTotal := iTotal + 1;
    iPassed := iPassed + 1;
    iStep := iStep + 1;
    udiStepElapsed_Ms := 0;
    WaitUntil := TRUE;
ELSE
    udiStepElapsed_Ms := udiStepElapsed_Ms + udiDt_Ms;
    IF udiStepElapsed_Ms >= udiTimeout_Ms THEN
        iTotal := iTotal + 1;
        iFailed := iFailed + 1;
        IF sFirstFail = 'NONE' THEN
            sFirstFail := Standard.CONCAT('TIMEOUT: ', sCaseName);
        END_IF
        eState := E_AsyncTestState.TIMEOUT;
    END_IF
    WaitUntil := FALSE;
END_IF

IF eState <> E_AsyncTestState.RUNNING THEN
    AssertNow := FALSE;
    RETURN;
END_IF

iTotal := iTotal + 1;
IF xCond THEN
    iPassed := iPassed + 1;
    AssertNow := TRUE;
ELSE
    iFailed := iFailed + 1;
    IF sFirstFail = 'NONE' THEN
        sFirstFail := sCaseName;
    END_IF
    eState := E_AsyncTestState.FAILED;
    AssertNow := FALSE;
END_IF

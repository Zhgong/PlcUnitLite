IF eState = E_AsyncTestState.RUNNING THEN
    IF iFailed = 0 THEN
        eState := E_AsyncTestState.PASSED;
    ELSE
        eState := E_AsyncTestState.FAILED;
    END_IF
END_IF

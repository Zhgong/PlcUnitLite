iTotal := iTotal + 1;
iFailed := iFailed + 1;
IF sFirstFail = 'NONE' THEN
    sFirstFail := sReason;
END_IF
eState := E_AsyncTestState.FAILED;

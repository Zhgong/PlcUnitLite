iTotal := iTotal + 1;
IF xCond THEN
    iPassed := iPassed + 1;
ELSE
    iFailed := iFailed + 1;
    xAllPassed := FALSE;
    IF sFirstFail = 'NONE' THEN
        sFirstFail := sCaseName;
    END_IF
END_IF
AssertTrue := xCond;

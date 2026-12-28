METHOD AssertTimeNear : BOOL
VAR_INPUT
    tExpected : TIME;
    tActual   : TIME;
    tTol      : TIME;
    sCaseName : STRING(80);
END_VAR
VAR
    tDiff : TIME;
END_VAR
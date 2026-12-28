IF tActual >= tExpected THEN
    tDiff := tActual - tExpected;
ELSE
    tDiff := tExpected - tActual;
END_IF
AssertTimeNear := AssertTrue(xCond := (tDiff <= tTol), sCaseName := sCaseName);
IF tActual >= tExpected THEN
    tDiff := tActual - tExpected;
ELSE
    tDiff := tExpected - tActual;
END_IF
xPass := (tDiff <= tTol);
IF (NOT xPass) AND (sFirstFail = 'NONE') THEN
    sMsg := Standard.CONCAT(sCaseName, ' [exp=');
    sMsg := Standard.CONCAT(sMsg, TIME_TO_STRING(tExpected));
    sMsg := Standard.CONCAT(sMsg, ', act=');
    sMsg := Standard.CONCAT(sMsg, TIME_TO_STRING(tActual));
    sMsg := Standard.CONCAT(sMsg, ']');
    AssertTimeNear := AssertTrue(xCond := FALSE, sCaseName := sMsg);
ELSE
    AssertTimeNear := AssertTrue(xCond := xPass, sCaseName := sCaseName);
END_IF

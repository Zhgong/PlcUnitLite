xPass := (ABS(rActual - rExpected) <= ABS(rTol));
IF (NOT xPass) AND (sFirstFail = 'NONE') THEN
    sMsg := Standard.CONCAT(sCaseName, ' [exp=');
    sMsg := Standard.CONCAT(sMsg, REAL_TO_STRING(rExpected));
    sMsg := Standard.CONCAT(sMsg, ', act=');
    sMsg := Standard.CONCAT(sMsg, REAL_TO_STRING(rActual));
    sMsg := Standard.CONCAT(sMsg, ']');
    AssertRealNear := AssertTrue(xCond := FALSE, sCaseName := sMsg);
ELSE
    AssertRealNear := AssertTrue(xCond := xPass, sCaseName := sCaseName);
END_IF

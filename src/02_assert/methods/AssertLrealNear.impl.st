xPass := (ABS(rActual - rExpected) <= ABS(rTol));
IF (NOT xPass) AND (sFirstFail = 'NONE') THEN
    sMsg := Standard.CONCAT(sCaseName, ' [exp=');
    sMsg := Standard.CONCAT(sMsg, LREAL_TO_STRING(rExpected));
    sMsg := Standard.CONCAT(sMsg, ', act=');
    sMsg := Standard.CONCAT(sMsg, LREAL_TO_STRING(rActual));
    sMsg := Standard.CONCAT(sMsg, ']');
    AssertLrealNear := AssertTrue(xCond := FALSE, sCaseName := sMsg);
ELSE
    AssertLrealNear := AssertTrue(xCond := xPass, sCaseName := sCaseName);
END_IF

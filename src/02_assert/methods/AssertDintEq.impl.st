xPass := (diExpected = diActual);
IF (NOT xPass) AND (sFirstFail = 'NONE') THEN
    sMsg := Standard.CONCAT(sCaseName, ' [exp=');
    sMsg := Standard.CONCAT(sMsg, DINT_TO_STRING(diExpected));
    sMsg := Standard.CONCAT(sMsg, ', act=');
    sMsg := Standard.CONCAT(sMsg, DINT_TO_STRING(diActual));
    sMsg := Standard.CONCAT(sMsg, ']');
    AssertDintEq := AssertTrue(xCond := FALSE, sCaseName := sMsg);
ELSE
    AssertDintEq := AssertTrue(xCond := xPass, sCaseName := sCaseName);
END_IF

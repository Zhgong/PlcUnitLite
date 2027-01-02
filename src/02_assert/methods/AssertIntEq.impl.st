xPass := (iExpected = iActual);
IF (NOT xPass) AND (sFirstFail = 'NONE') THEN
    sMsg := Standard.CONCAT(sCaseName, ' [exp=');
    sMsg := Standard.CONCAT(sMsg, INT_TO_STRING(iExpected));
    sMsg := Standard.CONCAT(sMsg, ', act=');
    sMsg := Standard.CONCAT(sMsg, INT_TO_STRING(iActual));
    sMsg := Standard.CONCAT(sMsg, ']');
    AssertIntEq := AssertTrue(xCond := FALSE, sCaseName := sMsg);
ELSE
    AssertIntEq := AssertTrue(xCond := xPass, sCaseName := sCaseName);
END_IF

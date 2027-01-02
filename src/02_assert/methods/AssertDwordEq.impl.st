xPass := (dwExpected = dwActual);
IF (NOT xPass) AND (sFirstFail = 'NONE') THEN
    sMsg := Standard.CONCAT(sCaseName, ' [exp=');
    sMsg := Standard.CONCAT(sMsg, DWORD_TO_STRING(dwExpected));
    sMsg := Standard.CONCAT(sMsg, ', act=');
    sMsg := Standard.CONCAT(sMsg, DWORD_TO_STRING(dwActual));
    sMsg := Standard.CONCAT(sMsg, ']');
    AssertDwordEq := AssertTrue(xCond := FALSE, sCaseName := sMsg);
ELSE
    AssertDwordEq := AssertTrue(xCond := xPass, sCaseName := sCaseName);
END_IF

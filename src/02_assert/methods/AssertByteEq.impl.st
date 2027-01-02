xPass := (bExpected = bActual);
IF (NOT xPass) AND (sFirstFail = 'NONE') THEN
    sMsg := Standard.CONCAT(sCaseName, ' [exp=');
    sMsg := Standard.CONCAT(sMsg, BYTE_TO_STRING(bExpected));
    sMsg := Standard.CONCAT(sMsg, ', act=');
    sMsg := Standard.CONCAT(sMsg, BYTE_TO_STRING(bActual));
    sMsg := Standard.CONCAT(sMsg, ']');
    AssertByteEq := AssertTrue(xCond := FALSE, sCaseName := sMsg);
ELSE
    AssertByteEq := AssertTrue(xCond := xPass, sCaseName := sCaseName);
END_IF

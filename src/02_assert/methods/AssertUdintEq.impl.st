xPass := (udiExpected = udiActual);
IF (NOT xPass) AND (sFirstFail = 'NONE') THEN
    sMsg := Standard.CONCAT(sCaseName, ' [exp=');
    sMsg := Standard.CONCAT(sMsg, UDINT_TO_STRING(udiExpected));
    sMsg := Standard.CONCAT(sMsg, ', act=');
    sMsg := Standard.CONCAT(sMsg, UDINT_TO_STRING(udiActual));
    sMsg := Standard.CONCAT(sMsg, ']');
    AssertUdintEq := AssertTrue(xCond := FALSE, sCaseName := sMsg);
ELSE
    AssertUdintEq := AssertTrue(xCond := xPass, sCaseName := sCaseName);
END_IF

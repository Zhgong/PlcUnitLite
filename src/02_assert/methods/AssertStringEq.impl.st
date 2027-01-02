xPass := (sExpected = sActual);
IF (NOT xPass) AND (sFirstFail = 'NONE') THEN
    sMsg := Standard.CONCAT(sCaseName, ' [exp=');
    sMsg := Standard.CONCAT(sMsg, Standard.LEFT(sExpected, 18));
    sMsg := Standard.CONCAT(sMsg, ', act=');
    sMsg := Standard.CONCAT(sMsg, Standard.LEFT(sActual, 18));
    sMsg := Standard.CONCAT(sMsg, ']');
    AssertStringEq := AssertTrue(xCond := FALSE, sCaseName := sMsg);
ELSE
    AssertStringEq := AssertTrue(xCond := xPass, sCaseName := sCaseName);
END_IF

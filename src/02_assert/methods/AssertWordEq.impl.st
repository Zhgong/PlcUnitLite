xPass := (wExpected = wActual);
IF (NOT xPass) AND (sFirstFail = 'NONE') THEN
    sMsg := Standard.CONCAT(sCaseName, ' [exp=');
    sMsg := Standard.CONCAT(sMsg, WORD_TO_STRING(wExpected));
    sMsg := Standard.CONCAT(sMsg, ', act=');
    sMsg := Standard.CONCAT(sMsg, WORD_TO_STRING(wActual));
    sMsg := Standard.CONCAT(sMsg, ']');
    AssertWordEq := AssertTrue(xCond := FALSE, sCaseName := sMsg);
ELSE
    AssertWordEq := AssertTrue(xCond := xPass, sCaseName := sCaseName);
END_IF

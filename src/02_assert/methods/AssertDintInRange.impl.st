xPass := ((diActual >= diMin) AND (diActual <= diMax));
IF (NOT xPass) AND (sFirstFail = 'NONE') THEN
    sMsg := Standard.CONCAT(sCaseName, ' [min=');
    sMsg := Standard.CONCAT(sMsg, DINT_TO_STRING(diMin));
    sMsg := Standard.CONCAT(sMsg, ', max=');
    sMsg := Standard.CONCAT(sMsg, DINT_TO_STRING(diMax));
    sMsg := Standard.CONCAT(sMsg, ', act=');
    sMsg := Standard.CONCAT(sMsg, DINT_TO_STRING(diActual));
    sMsg := Standard.CONCAT(sMsg, ']');
    AssertDintInRange := AssertTrue(xCond := FALSE, sCaseName := sMsg);
ELSE
    AssertDintInRange := AssertTrue(xCond := xPass, sCaseName := sCaseName);
END_IF

xPass := ((iActual >= iMin) AND (iActual <= iMax));
IF (NOT xPass) AND (sFirstFail = 'NONE') THEN
    sMsg := Standard.CONCAT(sCaseName, ' [min=');
    sMsg := Standard.CONCAT(sMsg, INT_TO_STRING(iMin));
    sMsg := Standard.CONCAT(sMsg, ', max=');
    sMsg := Standard.CONCAT(sMsg, INT_TO_STRING(iMax));
    sMsg := Standard.CONCAT(sMsg, ', act=');
    sMsg := Standard.CONCAT(sMsg, INT_TO_STRING(iActual));
    sMsg := Standard.CONCAT(sMsg, ']');
    AssertIntInRange := AssertTrue(xCond := FALSE, sCaseName := sMsg);
ELSE
    AssertIntInRange := AssertTrue(xCond := xPass, sCaseName := sCaseName);
END_IF

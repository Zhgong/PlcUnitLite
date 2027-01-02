xPass := ((rActual >= rMin) AND (rActual <= rMax));
IF (NOT xPass) AND (sFirstFail = 'NONE') THEN
    sMsg := Standard.CONCAT(sCaseName, ' [min=');
    sMsg := Standard.CONCAT(sMsg, LREAL_TO_STRING(rMin));
    sMsg := Standard.CONCAT(sMsg, ', max=');
    sMsg := Standard.CONCAT(sMsg, LREAL_TO_STRING(rMax));
    sMsg := Standard.CONCAT(sMsg, ', act=');
    sMsg := Standard.CONCAT(sMsg, LREAL_TO_STRING(rActual));
    sMsg := Standard.CONCAT(sMsg, ']');
    AssertLrealInRange := AssertTrue(xCond := FALSE, sCaseName := sMsg);
ELSE
    AssertLrealInRange := AssertTrue(xCond := xPass, sCaseName := sCaseName);
END_IF

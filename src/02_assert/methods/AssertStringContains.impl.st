xPass := (sSubstring = '') OR (Standard.FIND(sActual, sSubstring) > 0);
IF (NOT xPass) AND (sFirstFail = 'NONE') THEN
    sMsg := Standard.CONCAT(sCaseName, ' [sub=');
    sMsg := Standard.CONCAT(sMsg, Standard.LEFT(sSubstring, 18));
    sMsg := Standard.CONCAT(sMsg, ', act=');
    sMsg := Standard.CONCAT(sMsg, Standard.LEFT(sActual, 18));
    sMsg := Standard.CONCAT(sMsg, ']');
    AssertStringContains := AssertTrue(xCond := FALSE, sCaseName := sMsg);
ELSE
    AssertStringContains := AssertTrue(xCond := xPass, sCaseName := sCaseName);
END_IF

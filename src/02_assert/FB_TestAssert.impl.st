IF xReset THEN
    Reset();
    RETURN;
END_IF

AssertTrue(xCond := xCond, sCaseName := sCaseName);

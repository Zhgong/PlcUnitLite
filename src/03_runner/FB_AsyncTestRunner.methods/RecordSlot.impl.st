IF (iSlot < 1) OR (iSlot > PlcUnitConfig.MAX_SUITES) THEN
    RETURN;
END_IF

stSummary.arSuiteName[iSlot] := sName;
stSummary.arSuiteTotal[iSlot] := iTotal;
stSummary.arSuitePassed[iSlot] := iPassed;
stSummary.arSuiteFailed[iSlot] := iFailed;
stSummary.arSuitePass[iSlot] := (iFailed = 0) AND (iTotal > 0);
IF stSummary.arSuitePass[iSlot] THEN
    stSummary.arSuiteColor[iSlot] := 16#FFDCFCE7; (* Pastel green *)
ELSE
    stSummary.arSuiteColor[iSlot] := 16#FFFEE2E2; (* Pastel red *)
END_IF

stSummary.iTotal := stSummary.iTotal + iTotal;
stSummary.iPassed := stSummary.iPassed + iPassed;
stSummary.iFailed := stSummary.iFailed + iFailed;

IF (stSummary.sFirstFail = 'NONE') AND (sFirstFail <> '') AND (sFirstFail <> 'NONE') THEN
    stSummary.sFirstFail := sFirstFail;
END_IF

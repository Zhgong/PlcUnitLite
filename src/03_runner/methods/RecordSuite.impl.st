IF stSummary.iSuiteCount >= PlcUnitConfig.MAX_SUITES THEN
    RETURN;
END_IF

stSummary.iSuiteCount := stSummary.iSuiteCount + 1;
iIdx := stSummary.iSuiteCount;

stSummary.arSuiteName[iIdx] := sName;
stSummary.arSuiteTotal[iIdx] := iTotal;
stSummary.arSuitePassed[iIdx] := iPassed;
stSummary.arSuiteFailed[iIdx] := iFailed;
stSummary.arSuiteSkipped[iIdx] := iSkipped;
stSummary.arSuiteDuration_Ms[iIdx] := udiDuration_Ms;
stSummary.arSuitePass[iIdx] := (iFailed = 0) AND ((iTotal > 0) OR (iSkipped > 0));
IF stSummary.arSuitePass[iIdx] THEN
    stSummary.arSuiteColor[iIdx] := 16#FFDCFCE7; (* Pastel green *)
ELSE
    stSummary.arSuiteColor[iIdx] := 16#FFFEE2E2; (* Pastel red *)
END_IF

stSummary.iTotal := stSummary.iTotal + iTotal;
stSummary.iPassed := stSummary.iPassed + iPassed;
stSummary.iFailed := stSummary.iFailed + iFailed;
stSummary.iSkipped := stSummary.iSkipped + iSkipped;

IF (stSummary.sFirstFail = 'NONE') AND (sFirstFail <> '') AND (sFirstFail <> 'NONE') THEN
    stSummary.sFirstFail := sFirstFail;
END_IF

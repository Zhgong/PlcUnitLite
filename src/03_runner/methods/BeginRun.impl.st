stSummary.xDone := FALSE;
stSummary.xAllPassed := FALSE;
stSummary.iTotal := 0;
stSummary.iPassed := 0;
stSummary.iFailed := 0;
stSummary.iSkipped := 0;
stSummary.udiDuration_Ms := 0;
stSummary.iSuiteCount := 0;
stSummary.sFirstFail := 'NONE';
stSummary.sStatusText := 'RUNNING...';
stSummary.dwBannerColor := 16#FFDBEAFE;
tRunStart := TIME();

FOR i := 1 TO PlcUnitConfig.MAX_SUITES DO
    stSummary.arSuiteName[i] := '';
    stSummary.arSuiteTotal[i] := 0;
    stSummary.arSuitePassed[i] := 0;
    stSummary.arSuiteFailed[i] := 0;
    stSummary.arSuiteSkipped[i] := 0;
    stSummary.arSuiteDuration_Ms[i] := 0;
    stSummary.arSuitePass[i] := FALSE;
    stSummary.arSuiteColor[i] := 16#FFF1F5F9;
END_FOR

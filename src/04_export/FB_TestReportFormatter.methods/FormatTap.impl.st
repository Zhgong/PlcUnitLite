Clear();
sFormat := 'TAP13';

iCount := stSummary.iSuiteCount;
IF iCount < 0 THEN
    iCount := 0;
ELSIF iCount > PlcUnitConfig.MAX_SUITES THEN
    iCount := PlcUnitConfig.MAX_SUITES;
END_IF

IF iLineCount < PlcUnitConfig.MAX_REPORT_LINES THEN
    iLineCount := iLineCount + 1;
    arLines[iLineCount] := 'TAP version 13';
END_IF

IF iLineCount < PlcUnitConfig.MAX_REPORT_LINES THEN
    iLineCount := iLineCount + 1;
    arLines[iLineCount] := Standard.CONCAT('1..', INT_TO_STRING(iCount));
END_IF

FOR i := 1 TO iCount DO
    IF iLineCount < PlcUnitConfig.MAX_REPORT_LINES THEN
        IF stSummary.arSuitePass[i] THEN
            sLine := Standard.CONCAT('ok ', INT_TO_STRING(i));
            sLine := Standard.CONCAT(sLine, ' - ');
            sLine := Standard.CONCAT(sLine, stSummary.arSuiteName[i]);
            sLine := Standard.CONCAT(sLine, ' (');
            sLine := Standard.CONCAT(sLine, INT_TO_STRING(stSummary.arSuitePassed[i]));
            sLine := Standard.CONCAT(sLine, '/');
            sLine := Standard.CONCAT(sLine, INT_TO_STRING(stSummary.arSuiteTotal[i]));
            sLine := Standard.CONCAT(sLine, ')');
        ELSE
            sLine := Standard.CONCAT('not ok ', INT_TO_STRING(i));
            sLine := Standard.CONCAT(sLine, ' - ');
            sLine := Standard.CONCAT(sLine, stSummary.arSuiteName[i]);
            sLine := Standard.CONCAT(sLine, ' (');
            sLine := Standard.CONCAT(sLine, INT_TO_STRING(stSummary.arSuitePassed[i]));
            sLine := Standard.CONCAT(sLine, '/');
            sLine := Standard.CONCAT(sLine, INT_TO_STRING(stSummary.arSuiteTotal[i]));
            sLine := Standard.CONCAT(sLine, ', failed=');
            sLine := Standard.CONCAT(sLine, INT_TO_STRING(stSummary.arSuiteFailed[i]));
            sLine := Standard.CONCAT(sLine, ')');
        END_IF
        iLineCount := iLineCount + 1;
        arLines[iLineCount] := sLine;
    END_IF
END_FOR

IF iLineCount < PlcUnitConfig.MAX_REPORT_LINES THEN
    sLine := Standard.CONCAT('# summary: ', stSummary.sStatusText);
    sLine := Standard.CONCAT(sLine, ' total=');
    sLine := Standard.CONCAT(sLine, INT_TO_STRING(stSummary.iTotal));
    sLine := Standard.CONCAT(sLine, ' passed=');
    sLine := Standard.CONCAT(sLine, INT_TO_STRING(stSummary.iPassed));
    sLine := Standard.CONCAT(sLine, ' failed=');
    sLine := Standard.CONCAT(sLine, INT_TO_STRING(stSummary.iFailed));
    sLine := Standard.CONCAT(sLine, ' run=');
    sLine := Standard.CONCAT(sLine, INT_TO_STRING(stSummary.iRunCount));
    iLineCount := iLineCount + 1;
    arLines[iLineCount] := sLine;
END_IF

IF (stSummary.iFailed > 0) AND (stSummary.sFirstFail <> 'NONE') AND (stSummary.sFirstFail <> '') THEN
    IF iLineCount < PlcUnitConfig.MAX_REPORT_LINES THEN
        iLineCount := iLineCount + 1;
        arLines[iLineCount] := Standard.CONCAT('# first_fail: ', stSummary.sFirstFail);
    END_IF
END_IF

FormatTap := iLineCount;
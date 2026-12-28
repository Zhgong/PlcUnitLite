Clear();
sFormat := 'CSV';

iCount := stSummary.iSuiteCount;
IF iCount < 0 THEN
    iCount := 0;
ELSIF iCount > PlcUnitConfig.MAX_SUITES THEN
    iCount := PlcUnitConfig.MAX_SUITES;
END_IF

IF iLineCount < PlcUnitConfig.MAX_REPORT_LINES THEN
    iLineCount := iLineCount + 1;
    arLines[iLineCount] := 'index,suite,total,passed,failed,skipped,duration_ms,status';
END_IF

FOR i := 1 TO iCount DO
    IF iLineCount < PlcUnitConfig.MAX_REPORT_LINES THEN
        IF stSummary.arSuitePass[i] THEN
            sStatus := 'PASS';
        ELSE
            sStatus := 'FAIL';
        END_IF
        sLine := Standard.CONCAT(INT_TO_STRING(i), ',');
        sLine := Standard.CONCAT(sLine, stSummary.arSuiteName[i]);
        sLine := Standard.CONCAT(sLine, ',');
        sLine := Standard.CONCAT(sLine, INT_TO_STRING(stSummary.arSuiteTotal[i]));
        sLine := Standard.CONCAT(sLine, ',');
        sLine := Standard.CONCAT(sLine, INT_TO_STRING(stSummary.arSuitePassed[i]));
        sLine := Standard.CONCAT(sLine, ',');
        sLine := Standard.CONCAT(sLine, INT_TO_STRING(stSummary.arSuiteFailed[i]));
        sLine := Standard.CONCAT(sLine, ',');
        sLine := Standard.CONCAT(sLine, INT_TO_STRING(stSummary.arSuiteSkipped[i]));
        sLine := Standard.CONCAT(sLine, ',');
        sLine := Standard.CONCAT(sLine, UDINT_TO_STRING(stSummary.arSuiteDuration_Ms[i]));
        sLine := Standard.CONCAT(sLine, ',');
        sLine := Standard.CONCAT(sLine, sStatus);
        iLineCount := iLineCount + 1;
        arLines[iLineCount] := sLine;
    END_IF
END_FOR

IF iLineCount < PlcUnitConfig.MAX_REPORT_LINES THEN
    IF stSummary.xAllPassed THEN
        sStatus := 'PASS';
    ELSE
        sStatus := 'FAIL';
    END_IF
    sLine := Standard.CONCAT('SUMMARY,', stSummary.sStatusText);
    sLine := Standard.CONCAT(sLine, ',');
    sLine := Standard.CONCAT(sLine, INT_TO_STRING(stSummary.iTotal));
    sLine := Standard.CONCAT(sLine, ',');
    sLine := Standard.CONCAT(sLine, INT_TO_STRING(stSummary.iPassed));
    sLine := Standard.CONCAT(sLine, ',');
    sLine := Standard.CONCAT(sLine, INT_TO_STRING(stSummary.iFailed));
    sLine := Standard.CONCAT(sLine, ',');
    sLine := Standard.CONCAT(sLine, INT_TO_STRING(stSummary.iSkipped));
    sLine := Standard.CONCAT(sLine, ',');
    sLine := Standard.CONCAT(sLine, UDINT_TO_STRING(stSummary.udiDuration_Ms));
    sLine := Standard.CONCAT(sLine, ',');
    sLine := Standard.CONCAT(sLine, sStatus);
    iLineCount := iLineCount + 1;
    arLines[iLineCount] := sLine;
END_IF

FormatCsv := iLineCount;
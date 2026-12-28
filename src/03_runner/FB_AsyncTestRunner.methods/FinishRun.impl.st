stSummary.iRunCount := stSummary.iRunCount + 1;
stSummary.udiDuration_Ms := TIME_TO_UDINT(TIME() - tRunStart);
stSummary.xDone := TRUE;
stSummary.xAllPassed := (stSummary.iFailed = 0) AND ((stSummary.iTotal > 0) OR (stSummary.iSkipped > 0));

IF stSummary.xAllPassed THEN
    sTmp := Standard.CONCAT('ALL ', INT_TO_STRING(stSummary.iPassed));
    sTmp := Standard.CONCAT(sTmp, ' / ');
    sTmp := Standard.CONCAT(sTmp, INT_TO_STRING(stSummary.iTotal));
    stSummary.sStatusText := Standard.CONCAT(sTmp, ' PASSED');
    stSummary.dwBannerColor := 16#FFDCFCE7;
ELSE
    sTmp := Standard.CONCAT('FAILED: ', INT_TO_STRING(stSummary.iFailed));
    sTmp := Standard.CONCAT(sTmp, ' / ');
    stSummary.sStatusText := Standard.CONCAT(sTmp, INT_TO_STRING(stSummary.iTotal));
    stSummary.dwBannerColor := 16#FFFEE2E2;
END_IF

IF (iSlot < 1) OR (iSlot > PlcUnitConfig.MAX_SUITES) THEN
    RETURN;
END_IF

arSlotStart[iSlot] := TIME();
stSummary.arSuiteName[iSlot] := sName;
stSummary.arSuiteColor[iSlot] := 16#FFFEF3C7; (* Amber running card *)
stSummary.sStatusText := Standard.CONCAT('RUN: ', sName);

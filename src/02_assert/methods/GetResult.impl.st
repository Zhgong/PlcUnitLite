udiDuration_Ms := TIME_TO_UDINT(TIME() - tStart);
GetResult.sName := sName;
GetResult.iTotal := iTotal;
GetResult.iPassed := iPassed;
GetResult.iFailed := iFailed;
GetResult.xAllPassed := xAllPassed;
GetResult.sFirstFail := sFirstFail;
GetResult.iSkipped := iSkipped;
GetResult.udiDuration_Ms := udiDuration_Ms;
IF xAllPassed THEN
    GetResult.dwColor := 16#FFDCFCE7; (* Pastel green *)
ELSE
    GetResult.dwColor := 16#FFFEE2E2; (* Pastel red *)
END_IF
